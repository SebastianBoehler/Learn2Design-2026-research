"""Fail-closed held-submit Slurm lifecycle for ML Cloud campaigns."""

from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
from typing import Iterator, Protocol

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_spec import SlurmJob, SlurmJobSpec, SlurmTerminal


class SubmissionAcknowledgementLost(RuntimeError):
    """Slurm may have accepted the job but its job-ID response was lost."""


class DuplicateSubmission(RuntimeError):
    """The immutable task identity has already been used."""


class ControllerBusy(RuntimeError):
    """Another controller owns this exact task identity."""


class SlurmJobFailed(RuntimeError):
    """A released Slurm job reached a non-successful terminal outcome."""


class Scheduler(Protocol):
    def live_cluster(self) -> str: ...
    def nonce_exists(self, user: str, nonce: str) -> bool: ...
    def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]: ...
    def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str: ...
    def inspect(self, job_id: str) -> SlurmJob: ...
    def release(self, job_id: str) -> None: ...
    def cancel(self, job_id: str) -> None: ...
    def terminal(self, job_id: str) -> SlurmTerminal: ...


def _require_job(spec: SlurmJobSpec, job: SlurmJob, job_id: str, *, held: bool) -> None:
    expected = {
        "job_id": job_id,
        "job_name": spec.job_name,
        "cluster": spec.cluster,
        "user": spec.user,
        "account": spec.account,
        "partition": spec.partition,
        "qos": spec.qos,
        "comment": spec.submission_nonce,
        "nodes": spec.nodes,
        "tasks": spec.tasks,
        "cpus": spec.cpus,
        "gpus": spec.gpus,
        "memory": spec.memory,
        "time_limit": spec.time_limit,
        "stdout_path": str(spec.stdout_path).replace("%j", job_id),
        "stderr_path": str(spec.stderr_path).replace("%j", job_id),
        "work_dir": str(spec.campaign_dir),
    }
    for field, value in expected.items():
        if getattr(job, field) != value:
            raise RuntimeError(f"Slurm {field} mismatch")
    if held and not job.held:
        raise RuntimeError("Slurm job is not held")


def _validate_inputs(scheduler: Scheduler, spec: SlurmJobSpec, batch: bytes) -> None:
    spec.validate()
    if hashlib.sha256(batch).hexdigest() != spec.script_sha256:
        raise ValueError("batch script fingerprint mismatch")
    if scheduler.live_cluster() != spec.cluster:
        raise RuntimeError("Slurm cluster mismatch")


def _attempt(spec: SlurmJobSpec) -> dict[str, object]:
    return {
        "schema": "learn2design.slurm-attempt.v1",
        "task_id": spec.task_id,
        "submission_nonce": spec.submission_nonce,
        "cluster": spec.cluster,
        "user": spec.user,
        "script_sha256": spec.script_sha256,
    }


def _read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"durable Slurm row is not an object: {path}")
    return value


@contextmanager
def _task_lock(path: Path) -> Iterator[None]:
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ControllerBusy(f"Slurm controller lock is already held: {path}") from error
        yield
    finally:
        os.close(descriptor)


class SlurmController:
    """Submit one frozen job and preserve its exact terminal result."""

    def __init__(self, scheduler: Scheduler) -> None:
        self.scheduler = scheduler

    def _finish(self, spec: SlurmJobSpec, job_id: str) -> SlurmTerminal:
        final = self.scheduler.terminal(job_id)
        if final.job_id != job_id:
            raise RuntimeError("terminal Slurm identity is incomplete")
        result_hash = hashlib.sha256(spec.result_path.read_bytes()).hexdigest() if spec.result_path.is_file() else None
        write_json_durable_no_clobber(
            spec.campaign_dir / "terminal.json",
            {
                **spec.identity(job_id),
                "schema": "learn2design.slurm-terminal.v1",
                "state": final.state,
                "exit_code": final.exit_code,
                "elapsed": final.elapsed,
                "result_sha256": result_hash,
            },
        )
        if final.state != "COMPLETED" or final.exit_code != "0:0" or result_hash is None:
            raise SlurmJobFailed(
                f"Slurm job {job_id} ended {final.state} exit={final.exit_code} result={result_hash is not None}"
            )
        return final

    def _persist_identity_before_release(self, spec: SlurmJobSpec, job_id: str) -> None:
        expected = spec.identity(job_id)
        try:
            write_json_durable_no_clobber(spec.campaign_dir / "identity.json", expected)
            if _read_json(spec.campaign_dir / "identity.json") != expected:
                raise RuntimeError("durable Slurm identity readback mismatch")
        except BaseException as error:
            current = self.scheduler.inspect(job_id)
            _require_job(spec, current, job_id, held=True)
            self.scheduler.cancel(job_id)
            write_json_durable_no_clobber(
                spec.campaign_dir / "failure.json",
                {
                    **expected,
                    "schema": "learn2design.slurm-failure.v1",
                    "phase": "before-release",
                    "error_type": type(error).__name__,
                    "error": str(error),
                },
            )
            raise

    def run(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        _validate_inputs(self.scheduler, spec, batch)
        spec.campaign_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with _task_lock(spec.campaign_dir / ".controller.lock"):
            return self._run_locked(spec, batch)

    def _run_locked(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        root = spec.campaign_dir
        attempt = root / "attempt.json"
        identity = root / "identity.json"
        terminal = root / "terminal.json"
        failure = root / "failure.json"
        if any(path.exists() for path in (attempt, identity, terminal, failure)):
            raise DuplicateSubmission("Slurm task identity already exists")
        if self.scheduler.nonce_exists(spec.user, spec.submission_nonce):
            raise DuplicateSubmission("Slurm submission nonce already exists")
        write_json_durable_no_clobber(attempt, _attempt(spec))
        try:
            job_id = self.scheduler.submit_held(spec, batch)
        except SubmissionAcknowledgementLost:
            matches = self.scheduler.find_by_nonce(spec.user, spec.submission_nonce)
            if len(matches) != 1:
                raise RuntimeError(f"submission nonce reconciliation found {len(matches)} jobs")
            job_id = matches[0].job_id
        if not job_id.isdigit():
            raise RuntimeError("Slurm returned a non-numeric job ID")
        try:
            job = self.scheduler.inspect(job_id)
        except BaseException as error:
            self.scheduler.cancel(job_id)
            write_json_durable_no_clobber(
                failure,
                {
                    **spec.identity(job_id),
                    "schema": "learn2design.slurm-failure.v1",
                    "phase": "scheduler-inspect",
                    "error_type": type(error).__name__,
                    "error": str(error),
                },
            )
            raise
        try:
            _require_job(spec, job, job_id, held=True)
        except BaseException as error:
            write_json_durable_no_clobber(
                failure,
                {
                    **spec.identity(job_id),
                    "schema": "learn2design.slurm-failure.v1",
                    "phase": "identity-quarantine",
                    "observed": job.__dict__,
                    "error_type": type(error).__name__,
                    "error": str(error),
                },
            )
            raise
        self._persist_identity_before_release(spec, job_id)
        self.scheduler.release(job_id)
        return self._finish(spec, job_id)

    def recover(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        """Recover an accepted held job without invoking sbatch again."""
        _validate_inputs(self.scheduler, spec, batch)
        spec.campaign_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with _task_lock(spec.campaign_dir / ".controller.lock"):
            return self._recover_locked(spec)

    def _recover_locked(self, spec: SlurmJobSpec) -> SlurmTerminal:
        root = spec.campaign_dir
        attempt = root / "attempt.json"
        identity = root / "identity.json"
        terminal_path = root / "terminal.json"
        failure = root / "failure.json"
        if not attempt.is_file() or terminal_path.exists() or failure.exists():
            raise RuntimeError("Slurm task is not recoverable")
        if _read_json(attempt) != _attempt(spec):
            raise RuntimeError("durable Slurm attempt identity mismatch")
        if identity.is_file():
            row = _read_json(identity)
            job_id = row.get("job_id")
            if not isinstance(job_id, str) or not job_id.isdigit() or row != spec.identity(job_id):
                raise RuntimeError("durable Slurm identity mismatch")
            job = self.scheduler.inspect(job_id)
            _require_job(spec, job, job_id, held=False)
            if job.held:
                self.scheduler.release(job_id)
            return self._finish(spec, job_id)
        matches = self.scheduler.find_by_nonce(spec.user, spec.submission_nonce)
        if len(matches) != 1:
            raise RuntimeError(f"submission nonce reconciliation found {len(matches)} jobs")
        job = matches[0]
        _require_job(spec, job, job.job_id, held=True)
        self._persist_identity_before_release(spec, job.job_id)
        self.scheduler.release(job.job_id)
        return self._finish(spec, job.job_id)

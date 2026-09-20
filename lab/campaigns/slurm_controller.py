"""Fail-closed held-submit Slurm lifecycle for ML Cloud campaigns."""

from __future__ import annotations

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
from typing import Iterator, Protocol

from .slurm_control_store import require_nonce_reservation, reserve_nonce
from .slurm_errors import SlurmJobNotFound, SubmissionAcknowledgementLost
from .slurm_job_validation import (
    accounting_is_terminal,
    require_accounting,
    require_job as _require_job,
    validate_inputs as _validate_inputs,
)
from .slurm_records import (
    attempt_row as _attempt,
    persist_terminal,
    read_json as _read_json,
    read_submission,
    replay_terminal,
    is_recoverable_inspection_failure,
    write_checked as _write_checked,
    write_failure_preserving as _write_failure_preserving,
)
from .slurm_rollback import rollback_exact_held
from .slurm_spec import SlurmAccounting, SlurmJob, SlurmJobSpec, SlurmTerminal


class DuplicateSubmission(RuntimeError):
    """The immutable task identity has already been used."""


class ControllerBusy(RuntimeError):
    """Another controller owns this exact task identity."""


class SlurmJobFailed(RuntimeError):
    """A released Slurm job reached a non-successful terminal outcome."""


class Scheduler(Protocol):
    def live_cluster(self) -> str: ...
    def live_user(self) -> str: ...
    def nonce_exists(self, user: str, nonce: str) -> bool: ...
    def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]: ...
    def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str: ...
    def accounting(self, job_id: str) -> SlurmAccounting | None: ...
    def inspect(self, job_id: str) -> SlurmJob: ...
    def release(self, job_id: str) -> None: ...
    def cancel(self, job_id: str) -> None: ...
    def terminal(self, job_id: str) -> SlurmTerminal: ...


def _require_success(final: SlurmTerminal, result_hash: str | None) -> SlurmTerminal:
    if final.state != "COMPLETED" or final.exit_code != "0:0" or result_hash is None:
        raise SlurmJobFailed(
            f"Slurm job {final.job_id} ended {final.state} exit={final.exit_code} result={result_hash is not None}"
        )
    return final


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

    def __init__(self, scheduler: Scheduler, *, control_root: Path) -> None:
        if not control_root.is_absolute():
            raise ValueError("Slurm controller control_root must be absolute")
        self.scheduler = scheduler
        self.control_root = control_root

    def _finish(self, spec: SlurmJobSpec, job_id: str) -> SlurmTerminal:
        final = self.scheduler.terminal(job_id)
        if final.job_id != job_id:
            raise RuntimeError("terminal Slurm identity is incomplete")
        persist_terminal(spec, final)
        replayed, result_hash = replay_terminal(
            spec,
            spec.campaign_dir / "terminal.json",
            spec.campaign_dir / "identity.json",
        )
        return _require_success(replayed, result_hash)

    def _finish_accounting(self, spec: SlurmJobSpec, row: SlurmAccounting) -> SlurmTerminal:
        final = SlurmTerminal(row.job_id, row.state.rstrip("+"), row.exit_code, row.elapsed)
        persist_terminal(spec, final)
        replayed, result_hash = replay_terminal(
            spec,
            spec.campaign_dir / "terminal.json",
            spec.campaign_dir / "identity.json",
        )
        return _require_success(replayed, result_hash)

    def _resume_known_job(self, spec: SlurmJobSpec, job_id: str, *, identity_exists: bool) -> SlurmTerminal:
        accounting = self.scheduler.accounting(job_id)
        if accounting is not None:
            require_accounting(spec, accounting, job_id)
            if accounting_is_terminal(accounting):
                if not identity_exists:
                    raise RuntimeError("Slurm terminal accounting exists without verified identity")
                return self._finish_accounting(spec, accounting)
        try:
            job = self.scheduler.inspect(job_id)
        except SlurmJobNotFound as error:
            raise RuntimeError("Slurm job has no exact terminal accounting row") from error
        _require_job(spec, job, job_id, held=not identity_exists)
        if not identity_exists:
            self._persist_identity_before_release(spec, job_id)
        if job.held:
            self.scheduler.release(job_id)
        return self._finish(spec, job_id)

    def _persist_identity_before_release(self, spec: SlurmJobSpec, job_id: str) -> None:
        expected = spec.identity(job_id)
        try:
            _write_checked(
                spec.campaign_dir / "identity.json",
                expected,
                "durable Slurm identity readback mismatch",
            )
        except BaseException as error:
            rollback_exact_held(
                self.scheduler,
                spec,
                job_id,
                error,
                phase="before-release",
            )
            raise

    def _persist_submission(self, spec: SlurmJobSpec, job_id: str, acknowledgement: str) -> None:
        row = {
            **spec.identity(job_id),
            "schema": "learn2design.slurm-submission.v1",
            "acknowledgement": acknowledgement,
        }
        _write_checked(
            spec.campaign_dir / "submission.json",
            row,
            "durable Slurm submission readback mismatch",
        )

    def run(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        _validate_inputs(self.scheduler, spec, batch, self.control_root)
        with _task_lock(spec.campaign_dir / ".controller.lock"):
            return self._run_locked(spec, batch)

    def _run_locked(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        root = spec.campaign_dir
        attempt = root / "attempt.json"
        identity = root / "identity.json"
        submission = root / "submission.json"
        terminal = root / "terminal.json"
        rollback = root / "rollback.json"
        rollback_confirmed = root / "rollback-confirmed.json"
        failure = root / "failure.json"
        if (
            any(
                path.exists()
                for path in (attempt, submission, identity, rollback, rollback_confirmed, terminal, failure)
            )
            or spec.result_path.exists()
        ):
            raise DuplicateSubmission("Slurm task identity already exists")
        if self.scheduler.nonce_exists(spec.user, spec.submission_nonce):
            raise DuplicateSubmission("Slurm submission nonce already exists")
        try:
            reserve_nonce(self.control_root, spec, _attempt(spec))
        except FileExistsError as error:
            raise DuplicateSubmission("Slurm submission nonce is reserved by another task") from error
        _write_checked(attempt, _attempt(spec), "durable Slurm attempt readback mismatch")
        acknowledgement = "sbatch"
        try:
            job_id = self.scheduler.submit_held(spec, batch)
        except SubmissionAcknowledgementLost:
            matches = self.scheduler.find_by_nonce(spec.user, spec.submission_nonce)
            if len(matches) != 1:
                raise RuntimeError(f"submission nonce reconciliation found {len(matches)} jobs")
            job_id = matches[0].job_id
            acknowledgement = "nonce-reconciliation"
        if not job_id.isdigit():
            raise RuntimeError("Slurm returned a non-numeric job ID")
        try:
            self._persist_submission(spec, job_id, acknowledgement)
        except BaseException as error:

            def verify() -> None:
                job = self.scheduler.inspect(job_id)
                _require_job(spec, job, job_id, held=True)

            rollback_exact_held(
                self.scheduler,
                spec,
                job_id,
                error,
                phase="submission-persistence",
                verify=verify,
            )
            raise
        try:
            job = self.scheduler.inspect(job_id)
        except BaseException as error:
            _write_failure_preserving(
                failure,
                {
                    **spec.identity(job_id),
                    "schema": "learn2design.slurm-failure.v1",
                    "phase": "scheduler-inspect",
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "cleanup_status": "not-attempted-unverified",
                },
                error,
            )
            raise
        try:
            _require_job(spec, job, job_id, held=True)
        except BaseException as error:
            _write_failure_preserving(
                failure,
                {
                    **spec.identity(job_id),
                    "schema": "learn2design.slurm-failure.v1",
                    "phase": "identity-quarantine",
                    "observed": job.__dict__,
                    "error_type": type(error).__name__,
                    "error": str(error),
                    "cleanup_status": "not-attempted-identity-mismatch",
                },
                error,
            )
            raise
        self._persist_identity_before_release(spec, job_id)
        self.scheduler.release(job_id)
        return self._finish(spec, job_id)

    def recover(self, spec: SlurmJobSpec, batch: bytes) -> SlurmTerminal:
        """Recover an accepted held job without invoking sbatch again."""
        _validate_inputs(self.scheduler, spec, batch, self.control_root)
        with _task_lock(spec.campaign_dir / ".controller.lock"):
            return self._recover_locked(spec)

    def _recover_locked(self, spec: SlurmJobSpec) -> SlurmTerminal:
        root = spec.campaign_dir
        attempt = root / "attempt.json"
        submission = root / "submission.json"
        identity = root / "identity.json"
        terminal_path = root / "terminal.json"
        rollback = root / "rollback.json"
        rollback_confirmed = root / "rollback-confirmed.json"
        failure = root / "failure.json"
        require_nonce_reservation(self.control_root, spec, _attempt(spec))
        if not attempt.is_file():
            raise RuntimeError("Slurm task is not recoverable")
        if _read_json(attempt) != _attempt(spec):
            raise RuntimeError("durable Slurm attempt identity mismatch")
        if terminal_path.is_file():
            final, result_hash = replay_terminal(spec, terminal_path, identity)
            return _require_success(final, result_hash)
        if rollback.exists() or rollback_confirmed.exists():
            raise RuntimeError("Slurm task rollback prevents recovery")
        if identity.is_file():
            row = _read_json(identity)
            job_id = row.get("job_id")
            if not isinstance(job_id, str) or not job_id.isdigit() or row != spec.identity(job_id):
                raise RuntimeError("durable Slurm identity mismatch")
            if failure.exists() and not is_recoverable_inspection_failure(spec, failure, job_id):
                raise RuntimeError("Slurm task failure prevents recovery")
            return self._resume_known_job(spec, job_id, identity_exists=True)
        if submission.is_file():
            job_id, _acknowledgement = read_submission(spec, submission)
            if failure.exists() and not is_recoverable_inspection_failure(spec, failure, job_id):
                raise RuntimeError("Slurm task failure prevents recovery")
            return self._resume_known_job(spec, job_id, identity_exists=False)
        if failure.exists():
            raise RuntimeError("Slurm task failure prevents recovery")
        matches = self.scheduler.find_by_nonce(spec.user, spec.submission_nonce)
        if len(matches) != 1:
            raise RuntimeError(f"submission nonce reconciliation found {len(matches)} jobs")
        job = matches[0]
        _require_job(spec, job, job.job_id, held=True)
        self._persist_submission(spec, job.job_id, "nonce-reconciliation")
        self._persist_identity_before_release(spec, job.job_id)
        self.scheduler.release(job.job_id)
        return self._finish(spec, job.job_id)

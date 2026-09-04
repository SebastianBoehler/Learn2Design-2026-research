"""Durable fail-closed rollback for an exact verified held Slurm job."""

from __future__ import annotations

from collections.abc import Callable
import json
from pathlib import Path
from typing import Protocol

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_spec import SlurmJobSpec, SlurmTerminal


class RollbackScheduler(Protocol):
    def cancel(self, job_id: str) -> None: ...
    def terminal(self, job_id: str) -> SlurmTerminal: ...


def _read_object(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"durable rollback row is not an object: {path}")
    return value


def _write_checked(path: Path, row: dict[str, object]) -> None:
    write_json_durable_no_clobber(path, row)
    if _read_object(path) != row:
        raise RuntimeError(f"durable rollback readback mismatch: {path}")


def _note(original: BaseException, prefix: str, error: BaseException) -> None:
    original.add_note(f"{prefix}: {type(error).__name__}: {error}")


def rollback_exact_held(
    scheduler: RollbackScheduler,
    spec: SlurmJobSpec,
    job_id: str,
    original: BaseException,
    *,
    phase: str,
    verify: Callable[[], None] | None = None,
) -> None:
    """Record intent before cancellation and preserve the triggering exception."""
    root = spec.campaign_dir
    intent = {
        **spec.identity(job_id),
        "schema": "learn2design.slurm-rollback.v1",
        "phase": phase,
        "error_type": type(original).__name__,
        "error": str(original),
    }
    try:
        _write_checked(root / "rollback.json", intent)
    except BaseException as error:
        _note(original, "rollback intent was not durable; exact job was not cancelled", error)
        _write_failure_best_effort(spec, job_id, original, phase, "unconfirmed", error)
        return

    if verify is not None:
        try:
            verify()
        except BaseException as error:
            _note(original, "exact held-job verification failed; job was not cancelled", error)
            _write_failure_best_effort(spec, job_id, original, phase, "unconfirmed", error)
            return

    cancel_error: BaseException | None = None
    try:
        scheduler.cancel(job_id)
    except BaseException as error:
        cancel_error = error

    terminal_error: BaseException | None = None
    try:
        final = scheduler.terminal(job_id)
        if final.job_id != job_id:
            raise RuntimeError("rollback terminal Slurm identity mismatch")
        confirmed = {
            **spec.identity(job_id),
            "schema": "learn2design.slurm-rollback-confirmed.v1",
            "state": final.state,
            "exit_code": final.exit_code,
            "elapsed": final.elapsed,
        }
        _write_checked(root / "rollback-confirmed.json", confirmed)
    except BaseException as error:
        terminal_error = error

    if cancel_error is not None:
        _note(original, "exact-job cancellation acknowledgement failed", cancel_error)
    if terminal_error is not None:
        _note(original, "exact-job rollback remains unconfirmed", terminal_error)
    cleanup_status = "confirmed" if terminal_error is None else "unconfirmed"
    _write_failure_best_effort(
        spec,
        job_id,
        original,
        phase,
        cleanup_status,
        terminal_error or cancel_error,
    )


def _write_failure_best_effort(
    spec: SlurmJobSpec,
    job_id: str,
    original: BaseException,
    phase: str,
    cleanup_status: str,
    cleanup_error: BaseException | None,
) -> None:
    row: dict[str, object] = {
        **spec.identity(job_id),
        "schema": "learn2design.slurm-failure.v1",
        "phase": phase,
        "error_type": type(original).__name__,
        "error": str(original),
        "cleanup_status": cleanup_status,
    }
    if cleanup_error is not None:
        row["cleanup_error_type"] = type(cleanup_error).__name__
        row["cleanup_error"] = str(cleanup_error)
    try:
        _write_checked(spec.campaign_dir / "failure.json", row)
    except BaseException as error:
        _note(original, "durable failure row could not be written", error)

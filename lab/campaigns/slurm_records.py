"""Exact durable rows shared by the Slurm controller lifecycle."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import cast

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_spec import SlurmJob, SlurmJobSpec, SlurmTerminal


def attempt_row(spec: SlurmJobSpec) -> dict[str, object]:
    return {"schema": "learn2design.slurm-attempt.v2", "spec": spec.as_dict()}


def read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"durable Slurm row is not an object: {path}")
    return value


def write_checked(path: Path, row: dict[str, object], message: str) -> None:
    write_json_durable_no_clobber(path, row)
    if read_json(path) != row:
        raise RuntimeError(message)


def write_failure_preserving(path: Path, row: dict[str, object], original: BaseException) -> None:
    try:
        write_checked(path, row, "durable Slurm failure readback mismatch")
    except BaseException as error:
        original.add_note(f"durable failure row could not be written: {type(error).__name__}: {error}")


def result_sha256(spec: SlurmJobSpec) -> str | None:
    return hashlib.sha256(spec.result_path.read_bytes()).hexdigest() if spec.result_path.is_file() else None


def read_submission(spec: SlurmJobSpec, path: Path) -> tuple[str, str]:
    row = read_json(path)
    job_id = row.get("job_id")
    acknowledgement = row.get("acknowledgement")
    if (
        not isinstance(job_id, str)
        or not job_id.isdigit()
        or acknowledgement not in {"sbatch", "nonce-reconciliation"}
        or row
        != {
            **spec.identity(job_id),
            "schema": "learn2design.slurm-submission.v1",
            "acknowledgement": acknowledgement,
        }
    ):
        raise RuntimeError("durable Slurm submission identity mismatch")
    assert isinstance(acknowledgement, str)
    return job_id, acknowledgement


def is_recoverable_inspection_failure(spec: SlurmJobSpec, path: Path, job_id: str) -> bool:
    row = read_json(path)
    identity = {**spec.identity(job_id), "schema": "learn2design.slurm-failure.v1"}
    if any(row.get(field) != value for field, value in identity.items()):
        return False
    if row.get("phase") == "identity-quarantine":
        from .slurm_job_validation import require_job
        if (row.get("error") != "Slurm time_limit mismatch"
                or row.get("error_type") != "RuntimeError"
                or row.get("cleanup_status") != "not-attempted-identity-mismatch"
                or set(row) != set(identity) | {"phase", "error_type", "error", "cleanup_status", "observed"}):
            return False
        try:
            require_job(spec, SlurmJob(**row["observed"]), job_id, held=True)
        except (TypeError, ValueError, RuntimeError):
            return False
        return True
    return (
        row.get("phase") == "scheduler-inspect"
        and row.get("cleanup_status") == "not-attempted-unverified"
        and isinstance(row.get("error_type"), str)
        and isinstance(row.get("error"), str)
        and set(row) == set(identity) | {"phase", "error_type", "error", "cleanup_status"}
    )


def persist_terminal(spec: SlurmJobSpec, final: SlurmTerminal) -> str | None:
    result_hash = result_sha256(spec)
    row = {
        **spec.identity(final.job_id),
        "schema": "learn2design.slurm-terminal.v1",
        "state": final.state,
        "exit_code": final.exit_code,
        "elapsed": final.elapsed,
        "result_sha256": result_hash,
    }
    write_checked(spec.campaign_dir / "terminal.json", row, "durable Slurm terminal readback mismatch")
    return result_hash


def replay_terminal(
    spec: SlurmJobSpec,
    terminal_path: Path,
    identity_path: Path,
) -> tuple[SlurmTerminal, str | None]:
    row = read_json(terminal_path)
    fields = (row.get("job_id"), row.get("state"), row.get("exit_code"), row.get("elapsed"))
    if not all(isinstance(value, str) for value in fields):
        raise RuntimeError("durable Slurm terminal fields are incomplete")
    job_id, state, exit_code, elapsed = cast(tuple[str, str, str, str], fields)
    expected = {
        **spec.identity(job_id),
        "schema": "learn2design.slurm-terminal.v1",
        "state": state,
        "exit_code": exit_code,
        "elapsed": elapsed,
        "result_sha256": row.get("result_sha256"),
    }
    if (
        not job_id.isdigit()
        or row != expected
        or not identity_path.is_file()
        or read_json(identity_path) != spec.identity(job_id)
    ):
        raise RuntimeError("durable Slurm terminal identity mismatch")
    result_hash = result_sha256(spec)
    if row["result_sha256"] != result_hash:
        raise RuntimeError("durable Slurm terminal result fingerprint mismatch")
    return SlurmTerminal(job_id, state, exit_code, elapsed), result_hash

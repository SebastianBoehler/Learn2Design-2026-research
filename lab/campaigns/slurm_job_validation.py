"""Exact scheduler identity checks for held and accounted Slurm jobs."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Protocol

from .slurm_control_store import ensure_private_directory
from .slurm_spec import SlurmAccounting, SlurmJob, SlurmJobSpec

_ACTIVE_STATES = frozenset(
    {
        "PENDING",
        "RUNNING",
        "CONFIGURING",
        "COMPLETING",
        "SUSPENDED",
        "RESIZING",
        "REQUEUED",
        "SIGNALING",
        "STAGE_OUT",
    }
)


class IdentityScheduler(Protocol):
    def live_cluster(self) -> str: ...
    def live_user(self) -> str: ...


def duration_seconds(value: str) -> int:
    match = re.fullmatch(r"(?:(\d+)-)?(\d+):(\d{2}):(\d{2})", value)
    if match is None:
        raise ValueError("unsupported finite Slurm duration")
    days, hours, minutes, seconds = (int(part or 0) for part in match.groups())
    if minutes >= 60 or seconds >= 60:
        raise ValueError("invalid Slurm duration")
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def validate_inputs(
    scheduler: IdentityScheduler,
    spec: SlurmJobSpec,
    batch: bytes,
    control_root: Path,
) -> None:
    spec.validate()
    if hashlib.sha256(batch).hexdigest() != spec.script_sha256:
        raise ValueError("batch script fingerprint mismatch")
    ensure_private_directory(control_root)
    ensure_private_directory(spec.campaign_dir)
    for path in (spec.stdout_path.parent, spec.stderr_path.parent, spec.result_path.parent):
        ensure_private_directory(path)
    if scheduler.live_cluster() != spec.cluster:
        raise RuntimeError("Slurm cluster mismatch")
    if scheduler.live_user() != spec.user:
        raise RuntimeError("Slurm user mismatch")


def require_job(spec: SlurmJobSpec, job: SlurmJob, job_id: str, *, held: bool) -> None:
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
        "cpus": spec.total_cpus,
        "gpus": spec.gpus,
        "memory": spec.memory,
        "time_limit": spec.time_limit,
        "stdout_path": str(spec.stdout_path).replace("%j", job_id),
        "stderr_path": str(spec.stderr_path).replace("%j", job_id),
        "work_dir": str(spec.campaign_dir),
    }
    for field, value in expected.items():
        observed = getattr(job, field)
        if field == "time_limit":
            observed, value = duration_seconds(observed), duration_seconds(value)
        if observed != value:
            raise RuntimeError(f"Slurm {field} mismatch")
    if held and not job.held:
        raise RuntimeError("Slurm job is not held")


def require_accounting(spec: SlurmJobSpec, row: SlurmAccounting, job_id: str) -> None:
    expected = {
        "job_id": job_id,
        "job_name": spec.job_name,
        "cluster": spec.cluster,
        "user": spec.user,
        "account": spec.account,
        "partition": spec.partition,
        "qos": spec.qos,
    }
    for field, value in expected.items():
        if getattr(row, field) != value:
            raise RuntimeError(f"Slurm accounting {field} mismatch")
    if not row.state or not row.exit_code or not row.elapsed:
        raise RuntimeError("Slurm accounting terminal fields are incomplete")


def accounting_is_terminal(row: SlurmAccounting) -> bool:
    return state_is_terminal(row.state)


def state_is_terminal(state: str) -> bool:
    return state.rstrip("+") not in _ACTIVE_STATES

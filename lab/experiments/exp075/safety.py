"""Zero-evaluation probe and provider-deadline safety checks."""

from __future__ import annotations

from datetime import UTC, datetime

from . import protocol
from .execution import SCIENTIFIC_DEADLINE_SECONDS

TASK_RECOVERY_SECONDS = 300
PLANNED_TASK_WALL_SECONDS = 780
CLEANUP_MARGIN_SECONDS = 240


def probe_identities(probe: dict) -> dict[tuple[int, int], dict]:
    identities = {}
    for row in probe.get("task_identities", []):
        key = (row.get("topology_seed"), row.get("optimizer_seed"))
        if key in identities:
            raise ValueError("duplicate runtime-probe task identity")
        for field in ("base_hash", "fork_state_fingerprint"):
            value = row.get(field)
            if (
                not isinstance(value, str)
                or len(value) != 64
                or any(character not in "0123456789abcdef" for character in value)
            ):
                raise ValueError(f"runtime probe has invalid {field}")
        if row.get("preclock_eval_count") != 0:
            raise ValueError("runtime probe performed a pre-clock Objective evaluation")
        identities[key] = row
    expected = {
        (topology_seed, optimizer_seed)
        for topology_seed in protocol.TOPOLOGY_SEEDS
        for optimizer_seed in protocol.OPTIMIZER_SEEDS
    }
    if set(identities) != expected:
        raise ValueError("runtime probe did not bind the complete EXP-075 matrix")
    return identities


def seconds_remaining(deadline: str) -> float:
    return (datetime.fromisoformat(deadline) - datetime.now(UTC)).total_seconds()


def require_operation_time(deadline: str, operation_seconds: int, label: str) -> None:
    remaining = seconds_remaining(deadline)
    required = operation_seconds + TASK_RECOVERY_SECONDS + CLEANUP_MARGIN_SECONDS
    if remaining < required:
        raise TimeoutError(f"provider deadline leaves {remaining:.1f}s, below exact {label} reserve {required}s")


def require_scientific_time(deadline: str, remaining_tasks: int) -> None:
    require_operation_time(deadline, SCIENTIFIC_DEADLINE_SECONDS, "scientific-task")
    remaining = seconds_remaining(deadline)
    planned = remaining_tasks * PLANNED_TASK_WALL_SECONDS + TASK_RECOVERY_SECONDS + CLEANUP_MARGIN_SECONDS
    if remaining_tasks > 1 and remaining < planned:
        raise TimeoutError(f"provider deadline leaves {remaining:.1f}s, below frozen remaining-matrix plan {planned}s")

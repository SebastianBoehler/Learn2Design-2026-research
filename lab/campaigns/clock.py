"""Competition-clock startup with explicit public warmup evidence."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ClockStartEvidence:
    preclock_eval_count: int
    events: tuple[str, str]


def _eval_count(objective: object) -> int:
    value = getattr(objective, "eval_count", None)
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Objective eval_count must be an integer")
    return value


def start_strict_clock(objective: object) -> ClockStartEvidence:
    """Warm up through the public API, prove zero evaluations, then log."""
    if _eval_count(objective) != 0:
        raise RuntimeError("pre-clock evaluation count must start at zero")
    warmup = getattr(objective, "warmup_value_and_grad_aux", None)
    if not callable(warmup):
        raise AttributeError("Objective has no public warmup_value_and_grad_aux method")
    warmup()
    count = _eval_count(objective)
    if count != 0:
        raise RuntimeError(f"pre-clock evaluation count must remain zero, got {count}")
    objective.start_logging()
    return ClockStartEvidence(count, ("objective_warmup", "start_logging"))

"""Strict-clock evidence for non-preemptible Objective evaluations."""

from __future__ import annotations


def atomic_boundary_evidence(
    trace: list[dict[str, object]],
    *,
    window_started_seconds: float,
    target_seconds: float,
) -> dict[str, float] | None:
    """Describe the final evaluation crossing a scheduled action boundary."""
    if not trace:
        return None
    final = trace[-1]
    evaluation_started = float(final["started_elapsed"]) - window_started_seconds
    evaluation_finished = float(final["elapsed"]) - window_started_seconds
    return {
        "target_seconds": target_seconds,
        "actual_seconds": evaluation_finished,
        "overshoot_seconds": max(0.0, evaluation_finished - target_seconds),
        "evaluation_started_seconds": evaluation_started,
        "evaluation_finished_seconds": evaluation_finished,
    }

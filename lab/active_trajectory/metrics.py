"""Causal runtime metric construction for trajectory decisions."""

from __future__ import annotations

import math

import jax
import numpy as np

from .features import build_causal_features


def _tree_norm(value: object) -> float:
    squared = sum(float(np.sum(np.square(np.asarray(leaf)))) for leaf in jax.tree.leaves(value))
    return math.sqrt(squared)


def _moment_norms(state: object) -> tuple[float, float]:
    found: list[tuple[float, float]] = []

    def visit(value: object) -> None:
        if hasattr(value, "mu") and hasattr(value, "nu"):
            found.append((_tree_norm(value.mu), _tree_norm(value.nu)))
            return
        if isinstance(value, (tuple, list)):
            for child in value:
                visit(child)

    visit(state)
    return found[0] if found else (0.0, 0.0)


def _rolling_improvement(history: list[float], width: int, current: float) -> float:
    finite = [value for value in history[-width:] if math.isfinite(value)]
    baseline = finite[0] if finite else current
    return current - baseline


def _rolling_fraction(history: list[bool], width: int) -> float:
    values = history[-width:]
    return sum(values) / len(values) if values else 0.0


def build_runtime_features(
    *,
    objective: object,
    total_scored_seconds: float,
    global_offset_seconds: float,
    params: object,
    archive_params: object,
    current_loss: float,
    archive_loss: float,
    grad: object,
    update: object,
    state: object,
    best_history: list[float],
    feasible_history: list[bool],
    prior_archive_loss: float,
) -> dict[str, float]:
    """Build and validate the exact online feature mapping."""
    grad_flat = np.ravel(np.asarray(grad))
    update_flat = np.ravel(np.asarray(update))
    denominator = float(np.linalg.norm(grad_flat) * np.linalg.norm(update_flat))
    raw_cosine = float(np.dot(grad_flat, update_flat) / denominator) if denominator else 0.0
    first_moment, second_moment = _moment_norms(state)
    snapshot = {
        "clock_fraction": min(
            1.0,
            (global_offset_seconds + float(objective.time_elapsed)) / total_scored_seconds,
        ),
        "current_archive_loss_gap": current_loss - archive_loss,
        "short_improvement": _rolling_improvement(best_history, 8, archive_loss),
        "long_improvement": _rolling_improvement(best_history, 32, archive_loss),
        "short_feasibility_fraction": _rolling_fraction(feasible_history, 8),
        "long_feasibility_fraction": _rolling_fraction(feasible_history, 32),
        "current_to_archive_l2": float(
            np.linalg.norm(np.asarray(params) - np.asarray(archive_params))
        ),
        "gradient_norm": float(np.linalg.norm(grad_flat)),
        "update_norm": float(np.linalg.norm(update_flat)),
        "raw_gradient_update_cosine": raw_cosine,
        "descent_alignment": -raw_cosine,
        "adam_first_moment_norm": first_moment,
        "adam_second_moment_norm": second_moment,
        "prior_archive_improvement": (
            archive_loss - prior_archive_loss if math.isfinite(prior_archive_loss) else 0.0
        ),
    }
    build_causal_features(snapshot)
    return snapshot

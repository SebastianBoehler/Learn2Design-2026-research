"""Pure equations used by every concept-lab rendering surface."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from statistics import fmean
from typing import Literal, Sequence


ResetAction = Literal["continue", "reset-current", "reanchor-archive"]
PenaltyKind = Literal["squashed", "relu", "quadratic", "zero"]


@dataclass(frozen=True)
class OptimizerSnapshot:
    """Normalized 2D teaching state; coordinates are not UIFO parameters."""

    current: tuple[float, float]
    archive: tuple[float, float]
    archive_loss: float
    first_moment: tuple[float, float]
    second_moment: tuple[float, float]
    step: int


def sigmoid_map(z: float, lower: float, upper: float) -> float:
    """Map an unbounded optimizer coordinate into open physical bounds."""
    if not lower < upper:
        raise ValueError("lower bound must be smaller than upper bound")
    if z >= 0:
        sigma = 1.0 / (1.0 + math.exp(-min(z, 745.0)))
    else:
        exp_z = math.exp(max(z, -745.0))
        sigma = exp_z / (1.0 + exp_z)
    value = lower + (upper - lower) * sigma
    return min(math.nextafter(upper, lower), max(math.nextafter(lower, upper), value))


def sensitivity_loss(log10_ratios: Sequence[float]) -> float:
    """Mean log10(candidate sensitivity / reference sensitivity)."""
    if not log10_ratios:
        raise ValueError("at least one sensitivity ratio is required")
    if not all(math.isfinite(value) for value in log10_ratios):
        raise ValueError("sensitivity ratios must be finite")
    return fmean(log10_ratios)


def power_diagnostics(ratios: Sequence[float], penalty_kind: PenaltyKind = "squashed") -> tuple[float, bool]:
    """Return summed numeric penalty and the independent physical flag."""
    if penalty_kind not in {"squashed", "relu", "quadratic", "zero"}:
        raise ValueError(f"unknown penalty kind: {penalty_kind}")
    if not all(math.isfinite(ratio) and ratio >= 0 for ratio in ratios):
        raise ValueError("power ratios must be finite and non-negative")
    excesses = [max(ratio - 1.0, 0.0) for ratio in ratios]
    if penalty_kind == "squashed":
        penalty = sum(excess / (1.0 + excess) for excess in excesses)
    elif penalty_kind == "relu":
        penalty = sum(excesses)
    elif penalty_kind == "quadratic":
        penalty = sum(excess * excess for excess in excesses)
    else:
        penalty = 0.0
    return penalty, all(ratio <= 1.0 for ratio in ratios)


def teaching_surface(x: float, y: float) -> float:
    """Declared analytic loss in normalized coordinates, never measured UIFO data."""
    basin = 0.18 * (x + 0.65) ** 2 + 0.24 * (y - 0.45) ** 2
    coupling = 0.09 * (x - y) ** 2
    ridge = 0.34 * math.sin(1.45 * x + 0.2) * math.cos(1.2 * y - 0.1)
    local_dip = -0.72 * math.exp(-((x + 0.75) ** 2 + (y - 0.55) ** 2) / 0.32)
    return basin + coupling + ridge + local_dip


def feasible_point(x: float, y: float) -> bool:
    """Analytic power-feasibility proxy inside the normalized box."""
    inside_box = abs(x) <= 2.4 and abs(y) <= 2.4
    normalized_power = ((x + 0.5) / 1.7) ** 2 + ((y - 0.1) / 1.25) ** 2
    return inside_box and normalized_power <= 1.0


def apply_reset(state: OptimizerSnapshot, action: ResetAction) -> OptimizerSnapshot:
    """Apply one of the three taught fork actions without changing the archive."""
    if action == "continue":
        return state
    zero = (0.0, 0.0)
    if action == "reset-current":
        return replace(state, first_moment=zero, second_moment=zero, step=0)
    if action == "reanchor-archive":
        return replace(state, current=state.archive, first_moment=zero, second_moment=zero, step=0)
    raise ValueError(f"unknown reset action: {action}")


def update_archive(
    state: OptimizerSnapshot,
    proposal: tuple[float, float],
    proposal_loss: float,
) -> OptimizerSnapshot:
    """Promote only a finite, feasible, strictly better proposal."""
    if math.isfinite(proposal_loss) and feasible_point(*proposal) and proposal_loss < state.archive_loss:
        return replace(state, archive=proposal, archive_loss=proposal_loss)
    return state

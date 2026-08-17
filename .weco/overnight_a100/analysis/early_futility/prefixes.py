"""Leakage-safe paired effects from frozen checkpoints or truncated traces."""

from __future__ import annotations

import math
from dataclasses import dataclass

from models import PairCurve, RunCurve


COARSE_FRACTIONS = (0.25, 0.50, 0.75)


@dataclass(frozen=True)
class PrefixEffect:
    experiment: str
    seed: int
    fraction: float
    control_loss: float
    candidate_loss: float
    raw_delta: float
    log_ratio: float | None
    normalized_delta: float | None


def _number(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be numeric")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite")
    return number


def _effect(pair: PairCurve, fraction: float, control: float, candidate: float) -> PrefixEffect:
    delta = candidate - control
    log_ratio = None
    if control > 0.0 and candidate > 0.0:
        log_ratio = math.log(candidate / control)
    normalized = delta / abs(control) if control != 0.0 else None
    return PrefixEffect(
        experiment=pair.experiment,
        seed=pair.seed,
        fraction=fraction,
        control_loss=control,
        candidate_loss=candidate,
        raw_delta=delta,
        log_ratio=log_ratio,
        normalized_delta=normalized,
    )


def coarse_effect(pair: PairCurve, fraction: float) -> PrefixEffect | None:
    """Extract an exact stored 25/50/75 percent checkpoint."""
    if fraction not in COARSE_FRACTIONS:
        raise ValueError(f"unsupported coarse checkpoint: {fraction}")
    control = pair.control.coarse_curve.get(fraction)
    candidate = pair.candidate.coarse_curve.get(fraction)
    if control is None or candidate is None:
        return None
    return _effect(
        pair,
        fraction,
        _number(control, "control checkpoint loss"),
        _number(candidate, "candidate checkpoint loss"),
    )


def _trace_loss(run: RunCurve, cutoff: float) -> float | None:
    previous = -math.inf
    selected = None
    for row in run.trace:
        elapsed = _number(row.get("elapsed"), "trace elapsed")
        if elapsed < previous:
            raise ValueError("trace elapsed must be monotone")
        previous = elapsed
        raw_loss = row.get("best_feasible_loss")
        if elapsed > cutoff or raw_loss is None:
            continue
        selected = _number(raw_loss, "trace best_feasible_loss")
    return selected


def fine_effect(pair: PairCurve, fraction: float) -> PrefixEffect | None:
    """Extract the last feasible observation at or before a strict time cutoff."""
    if not 0.0 < fraction <= 1.0 or not math.isfinite(fraction):
        raise ValueError("fine checkpoint fraction must be finite and in (0, 1]")
    control = _trace_loss(pair.control, fraction * pair.control.budget_seconds)
    candidate = _trace_loss(pair.candidate, fraction * pair.candidate.budget_seconds)
    if control is None or candidate is None:
        return None
    return _effect(pair, fraction, control, candidate)

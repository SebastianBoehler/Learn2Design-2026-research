"""Fail-closed causal optimizer-state feature encoding."""

from __future__ import annotations

import math
from numbers import Real
from typing import Mapping

import numpy as np


FEATURE_NAMES = (
    "clock_fraction",
    "current_archive_loss_gap",
    "short_improvement",
    "long_improvement",
    "short_feasibility_fraction",
    "long_feasibility_fraction",
    "current_to_archive_l2",
    "gradient_norm",
    "update_norm",
    "raw_gradient_update_cosine",
    "descent_alignment",
    "adam_first_moment_norm",
    "adam_second_moment_norm",
    "prior_archive_improvement",
)
_FRACTIONS = {
    "clock_fraction",
    "short_feasibility_fraction",
    "long_feasibility_fraction",
}
_NONNEGATIVE = {
    "current_to_archive_l2",
    "gradient_norm",
    "update_norm",
    "adam_first_moment_norm",
    "adam_second_moment_norm",
}
_PROHIBITED = {
    "future_loss",
    "future_feasibility",
    "post_action_value",
    "topology_seed",
}


def _finite_number(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{field} must be a finite real number")
    converted = float(value)
    if not math.isfinite(converted):
        raise ValueError(f"{field} must be a finite real number")
    return converted


def build_causal_features(snapshot: Mapping[str, object]) -> np.ndarray:
    """Encode the frozen causal fields in a stable order."""
    leaked = sorted(_PROHIBITED.intersection(snapshot))
    if leaked:
        raise ValueError(f"prohibited noncausal field: {leaked[0]}")
    values: list[float] = []
    for field in FEATURE_NAMES:
        if field not in snapshot:
            raise ValueError(f"missing causal feature: {field}")
        value = _finite_number(snapshot[field], field)
        if field in _FRACTIONS and not 0.0 <= value <= 1.0:
            raise ValueError(f"{field} must be between zero and one")
        if field in _NONNEGATIVE and value < 0.0:
            raise ValueError(f"{field} must be nonnegative")
        values.append(value)
    raw = values[FEATURE_NAMES.index("raw_gradient_update_cosine")]
    descent = values[FEATURE_NAMES.index("descent_alignment")]
    if not math.isclose(descent, -raw, rel_tol=1e-7, abs_tol=1e-7):
        raise ValueError("descent_alignment must equal negative raw cosine")
    return np.asarray(values, dtype=np.float32)

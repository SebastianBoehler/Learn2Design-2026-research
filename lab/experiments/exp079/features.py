"""Static and local differential features for EXP-079 starts."""

from __future__ import annotations

import math

import numpy as np


def feasibility_boundary_distance(
    observations: list[dict], *, alpha_archive: float, beta_rescue: float
) -> float | None:
    """Distance to the nearest sampled point with opposite feasibility."""
    selected = next(
        (item for item in observations
         if item["alpha_archive"] == alpha_archive and item["beta_rescue"] == beta_rescue),
        None,
    )
    if selected is None:
        raise ValueError("start is absent from the frozen EXP-078 grid")
    candidates = [item for item in observations if item["feasible"] is not selected["feasible"]]
    if not candidates:
        return None
    return min(math.hypot(item["alpha_archive"] - alpha_archive,
                          item["beta_rescue"] - beta_rescue) for item in candidates)


def directional_derivative(gradient: object, start: object, target: object) -> float | None:
    grad = np.asarray(gradient, dtype=np.float64).reshape(-1)
    direction = np.asarray(target, dtype=np.float64).reshape(-1) - np.asarray(
        start, dtype=np.float64
    ).reshape(-1)
    norm = float(np.linalg.norm(direction))
    if not norm:
        return None
    return float(np.dot(grad, direction / norm))

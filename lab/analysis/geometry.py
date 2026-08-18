"""Checkpoint-only geometry metrics that require no simulator evaluation."""

from __future__ import annotations

import math

import numpy as np


def _cosine(left: np.ndarray, right: np.ndarray) -> float | None:
    denominator = float(np.linalg.norm(left) * np.linalg.norm(right))
    if denominator == 0.0:
        return None
    value = float(np.dot(left, right) / denominator)
    return max(-1.0, min(1.0, value))


def checkpoint_geometry(*, current, archive, gradient) -> dict:
    current_array = np.asarray(current, dtype=float).reshape(-1)
    archive_array = np.asarray(archive, dtype=float).reshape(-1)
    gradient_array = np.asarray(gradient, dtype=float).reshape(-1)
    if not (current_array.shape == archive_array.shape == gradient_array.shape):
        raise ValueError("current, archive, and gradient must have equal shapes")
    if not all(np.isfinite(array).all() for array in (current_array, archive_array, gradient_array)):
        raise ValueError("checkpoint arrays must be finite")
    displacement = archive_array - current_array
    distance = float(np.linalg.norm(displacement))
    current_norm = float(np.linalg.norm(current_array))
    relative = distance / current_norm if current_norm else None
    return {
        "parameter_count": int(current_array.size),
        "archive_displacement_l2": distance,
        "relative_displacement": relative if relative is None or math.isfinite(relative) else None,
        "gradient_archive_displacement_cosine": _cosine(gradient_array, displacement),
    }

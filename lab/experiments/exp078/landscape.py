"""Pure action-aligned simplex geometry for EXP-078."""

from __future__ import annotations

import numpy as np


GRID_DENOMINATOR = 4
_EPSILON = 1e-12


def simplex_grid() -> tuple[tuple[float, float], ...]:
    """Return the frozen 15-point C/A/R barycentric grid, center first."""
    return tuple(
        (archive / GRID_DENOMINATOR, rescue / GRID_DENOMINATOR)
        for archive in range(GRID_DENOMINATOR + 1)
        for rescue in range(GRID_DENOMINATOR + 1 - archive)
    )


def simplex_point(
    current: object,
    archive: object,
    rescue: object,
    *,
    alpha: float,
    beta: float,
) -> np.ndarray:
    """Interpolate one point with C/A/R weights in bounded unit space."""
    if alpha < 0 or beta < 0 or alpha + beta > 1:
        raise ValueError("simplex weights must be non-negative and sum to at most one")
    arrays = tuple(np.asarray(value, dtype=np.float64).reshape(-1) for value in (current, archive, rescue))
    if len({array.shape for array in arrays}) != 1 or not all(np.isfinite(array).all() for array in arrays):
        raise ValueError("simplex vertices must be finite vectors with identical shape")
    return (1.0 - alpha - beta) * arrays[0] + alpha * arrays[1] + beta * arrays[2]


def action_point(
    current: object,
    archive: object,
    rescue: object,
    *,
    alpha: float,
    beta: float,
) -> np.ndarray:
    """Return exact vertices and unit-space interpolation for interior points."""
    arrays = tuple(np.asarray(value, dtype=np.float64).reshape(-1) for value in (current, archive, rescue))
    simplex_point(*arrays, alpha=alpha, beta=beta)  # Validate all inputs and weights.
    if (alpha, beta) == (0.0, 0.0):
        return arrays[0]
    if (alpha, beta) == (1.0, 0.0):
        return arrays[1]
    if (alpha, beta) == (0.0, 1.0):
        return arrays[2]
    units = tuple(unbounded_to_unit(value) for value in arrays)
    return unit_to_unbounded(simplex_point(*units, alpha=alpha, beta=beta))


def unbounded_to_unit(values: object) -> np.ndarray:
    """Map optimizer coordinates to topology-independent unit coordinates."""
    array = np.asarray(values, dtype=np.float64).reshape(-1)
    if not np.isfinite(array).all():
        raise ValueError("unbounded parameters must be finite")
    return np.exp(-np.logaddexp(0.0, -array))


def unit_to_unbounded(values: object) -> np.ndarray:
    """Map a strictly bounded unit vector back to optimizer coordinates."""
    array = np.asarray(values, dtype=np.float64).reshape(-1)
    if not np.isfinite(array).all() or np.any(array < 0) or np.any(array > 1):
        raise ValueError("unit parameters must be finite and lie in [0, 1]")
    clipped = np.clip(array, _EPSILON, 1.0 - _EPSILON)
    return np.log(clipped) - np.log1p(-clipped)

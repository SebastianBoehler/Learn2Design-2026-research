"""Confidence-gated role-prior rescue using documented public contracts."""

from __future__ import annotations

import hashlib
import re

import numpy as np


_DIGIT = re.compile(r"\d")
_LOGIT_EPSILON = 1e-12
_SATURATION_THRESHOLD = 1e-6


def _role_parts(role: object) -> tuple[tuple[str, str], ...]:
    if isinstance(role, (list, tuple)) and len(role) == 2 and all(
        isinstance(value, str) for value in role
    ):
        return ((role[0], role[1]),)
    try:
        parts = tuple((str(component), str(prop)) for component, prop in role)
    except (TypeError, ValueError) as error:
        raise ValueError("parameter role must contain component-property pairs") from error
    if not parts:
        raise ValueError("parameter role cannot be empty")
    return tuple(sorted(parts))


def canonical_role_key(role: object) -> str:
    """Remove coordinate digits while preserving semantic role information."""
    return "|".join(
        f"{_DIGIT.sub('#', component)}:{prop}" for component, prop in _role_parts(role)
    )


def _values_and_bounds(values: object, bounds: object) -> tuple[np.ndarray, np.ndarray]:
    array = np.asarray(values, dtype=np.float64).reshape(-1)
    limits = np.asarray(bounds, dtype=np.float64)
    if limits.shape != (2, len(array)):
        raise ValueError("parameter values and public bounds differ in dimension")
    if not np.isfinite(array).all() or not np.isfinite(limits).all():
        raise ValueError("parameter values and public bounds must be finite")
    if np.any(limits[0] >= limits[1]):
        raise ValueError("public bounds must have positive width")
    return array, limits


def bounded_to_unbounded(values: object, bounds: object) -> np.ndarray:
    bounded, limits = _values_and_bounds(values, bounds)
    if np.any(bounded < limits[0]) or np.any(bounded > limits[1]):
        raise ValueError("bounded parameters lie outside public bounds")
    unit = (bounded - limits[0]) / (limits[1] - limits[0])
    unit = np.clip(unit, _LOGIT_EPSILON, 1.0 - _LOGIT_EPSILON)
    return np.log(unit) - np.log1p(-unit)


def unbounded_to_bounded(values: object, bounds: object) -> np.ndarray:
    unbounded, limits = _values_and_bounds(values, bounds)
    unit = np.exp(-np.logaddexp(0.0, -unbounded))
    return limits[0] + (limits[1] - limits[0]) * unit


def array_hash(values: object) -> str:
    array = np.ascontiguousarray(np.asarray(values, dtype="<f8").reshape(-1))
    if not np.isfinite(array).all():
        raise ValueError("parameters must be finite before hashing")
    return hashlib.sha256(array.tobytes()).hexdigest()


def _artifact_contract(artifact: dict) -> tuple[float, int, float]:
    if not isinstance(artifact, dict) or artifact.get("local_gate_passed") is not True:
        raise PermissionError("role-prior artifact did not pass its local gate")
    try:
        alpha = float(artifact["config"]["alpha"])
        minimum_support = int(artifact["minimum_role_support"])
        maximum_error = float(artifact["maximum_role_q75_error"])
        maps = artifact["role_values"], artifact["role_support"], artifact["role_q75_error"]
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("role-prior artifact contract is incomplete") from error
    if (
        not np.isfinite(alpha)
        or not 0.0 <= alpha <= 1.0
        or minimum_support < 0
        or not np.isfinite(maximum_error)
        or maximum_error < 0.0
        or not all(isinstance(value, dict) for value in maps)
    ):
        raise ValueError("role-prior artifact contract is invalid")
    return alpha, minimum_support, maximum_error


def _saturation_stats(current: np.ndarray, candidate: np.ndarray) -> dict[str, object]:
    current_mask = (current <= _SATURATION_THRESHOLD) | (current >= 1 - _SATURATION_THRESHOLD)
    candidate_mask = (candidate <= _SATURATION_THRESHOLD) | (candidate >= 1 - _SATURATION_THRESHOLD)
    count = len(candidate)
    return {
        "threshold": _SATURATION_THRESHOLD,
        "current_count": int(np.count_nonzero(current_mask)),
        "candidate_count": int(np.count_nonzero(candidate_mask)),
        "new_count": int(np.count_nonzero(candidate_mask & ~current_mask)),
        "current_fraction": float(np.mean(current_mask)) if count else 0.0,
        "candidate_fraction": float(np.mean(candidate_mask)) if count else 0.0,
    }


def apply_confident_role_prior_rescue(
    objective: object, current_unbounded: object, artifact: dict
) -> tuple[np.ndarray, dict[str, object]]:
    """Blend authorized role targets into current bounded unit coordinates."""
    alpha, minimum_support, maximum_error = _artifact_contract(artifact)
    current, bounds = _values_and_bounds(current_unbounded, objective.bounds)
    roles = tuple(objective.optimization_pairs)
    if len(roles) != len(current):
        raise ValueError("optimization pairs and current parameters differ in dimension")
    widths = bounds[1] - bounds[0]
    current_bounded = unbounded_to_bounded(current, bounds)
    current_unit = (current_bounded - bounds[0]) / widths
    candidate_unit = current_unit.copy()
    authorized = np.zeros(len(current), dtype=bool)
    for index, role in enumerate(roles):
        key = canonical_role_key(role)
        try:
            support = int(artifact["role_support"].get(key, 0))
            error = float(artifact["role_q75_error"].get(key, float("inf")))
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid confidence data for role {key}") from exc
        if support < 0 or np.isnan(error):
            raise ValueError(f"invalid confidence data for role {key}")
        if support < minimum_support or error > maximum_error or key not in artifact["role_values"]:
            continue
        target = float(artifact["role_values"][key])
        if not np.isfinite(target):
            raise ValueError(f"role-prior prediction for {key} must be finite")
        authorized[index] = True
        candidate_unit[index] += alpha * (float(np.clip(target, 0, 1)) - candidate_unit[index])
    candidate_bounded = bounds[0] + widths * candidate_unit
    candidate = current.copy()
    if np.any(authorized):
        candidate[authorized] = bounded_to_unbounded(
            candidate_bounded[authorized], bounds[:, authorized]
        )
    if not np.isfinite(candidate).all():
        raise ValueError("role-prior rescue produced non-finite parameters")
    actual_bounded = unbounded_to_bounded(candidate, bounds)
    actual_unit = (actual_bounded - bounds[0]) / widths
    changed = candidate != current
    updated_count = int(np.count_nonzero(changed))
    return candidate, {
        "base_hash": array_hash(current),
        "current_params_hash": array_hash(current),
        "initial_params_hash": array_hash(candidate),
        "candidate_params_hash": array_hash(candidate),
        "authorized_count": int(np.count_nonzero(authorized)),
        "updated_count": updated_count,
        "updated_fraction": updated_count / len(current) if len(current) else 0.0,
        "bounded_l2_distance": float(np.linalg.norm(actual_bounded - current_bounded)),
        "unit_l2_distance": float(np.linalg.norm(actual_unit - current_unit)),
        "unbounded_l2_distance": float(np.linalg.norm(candidate - current)),
        "saturation": _saturation_stats(current_unit, actual_unit),
    }


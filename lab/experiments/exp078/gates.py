"""Fail-closed numerical gates for EXP-078."""

from __future__ import annotations

import math

import numpy as np


RTOL = 1e-8
ATOL = 1e-9


def check_center_replay(
    *,
    observed_loss: float,
    observed_feasible: bool,
    observed_grad: object,
    expected_loss: float,
    expected_feasible: bool,
    expected_grad: object,
) -> None:
    """Require the restored center to reproduce before probing its triangle."""
    if not math.isclose(observed_loss, expected_loss, rel_tol=RTOL, abs_tol=ATOL):
        raise RuntimeError("center replay loss mismatch")
    if observed_feasible is not expected_feasible:
        raise RuntimeError("center replay feasibility mismatch")
    observed = np.asarray(observed_grad, dtype=np.float64).reshape(-1)
    expected = np.asarray(expected_grad, dtype=np.float64).reshape(-1)
    if observed.shape != expected.shape or not np.allclose(observed, expected, rtol=RTOL, atol=ATOL):
        raise RuntimeError("center replay gradient mismatch")

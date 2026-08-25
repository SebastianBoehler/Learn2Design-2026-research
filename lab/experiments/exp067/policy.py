"""Fail-safe action policy frozen from EXP-065 development evidence."""

from __future__ import annotations

import math
from numbers import Real

from .protocol import ARCHIVE_RESET, ROLE_PRIOR_RESCUE


def choose_action(raw_cosine: object, *, rescue_available: bool = True) -> str:
    """Choose rescue only for a finite, strictly positive raw cosine."""
    if isinstance(raw_cosine, bool) or not isinstance(raw_cosine, Real):
        return ARCHIVE_RESET
    value = float(raw_cosine)
    return (
        ROLE_PRIOR_RESCUE
        if math.isfinite(value) and value > 0 and rescue_available
        else ARCHIVE_RESET
    )

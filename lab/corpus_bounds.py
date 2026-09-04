"""Audited corpus boundary correction before prospective retrieval experiments."""
from __future__ import annotations

import numpy as np

# Maximum observed across 823 negative-loss donors: 1.116e-12 of range.
MAXIMUM_UNIT_EXCESS = 2e-12


def prepare_bounded_donor(values, bounds):
    """Return a copy and correction record; reject unaudited boundary violations."""
    values = np.asarray(values, dtype=np.float64)
    bounds = np.asarray(bounds, dtype=np.float64)
    if values.ndim != 1 or not values.size or bounds.shape != (2, values.size):
        raise ValueError('donor and bounds dimensions do not match')
    if not np.isfinite(values).all() or not np.isfinite(bounds).all():
        raise ValueError('donor and bounds must be finite')
    widths = bounds[1] - bounds[0]
    if not np.isfinite(widths).all() or np.any(widths <= 0):
        raise ValueError('bounds must have finite positive widths')
    excess = np.maximum(np.maximum(bounds[0] - values, values - bounds[1]), 0)
    unit_excess = excess / widths
    if np.any(unit_excess > MAXIMUM_UNIT_EXCESS):
        raise ValueError('donor exceeds the audited boundary correction limit')
    corrected = np.clip(values, bounds[0], bounds[1])
    changed = np.flatnonzero(corrected != values)
    return corrected, {
        'maximum_allowed_unit_excess': MAXIMUM_UNIT_EXCESS,
        'maximum_observed_unit_excess': float(unit_excess.max()),
        'corrections': [{'index': int(i), 'before': float(values[i]),
                         'after': float(corrected[i])} for i in changed],
        'feasibility_revalidated': False,
    }

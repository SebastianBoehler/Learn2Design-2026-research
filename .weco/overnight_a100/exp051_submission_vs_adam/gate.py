"""Challenge-aligned paired performance gate."""

from __future__ import annotations

import math
import statistics

import numpy as np

from protocol import BOOTSTRAP_CONFIDENCE, BOOTSTRAP_SAMPLES, BOOTSTRAP_SEED, TOPOLOGY_SEEDS


def paired_bootstrap_upper(deltas: list[float]) -> float:
    if len(deltas) != len(TOPOLOGY_SEEDS) or not all(math.isfinite(x) for x in deltas):
        raise ValueError("paired bootstrap requires ten finite deltas")
    values = np.asarray(deltas, dtype=np.float64)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    indices = rng.integers(0, len(values), size=(BOOTSTRAP_SAMPLES, len(values)))
    means = values[indices].mean(axis=1)
    return float(np.quantile(means, BOOTSTRAP_CONFIDENCE, method="higher"))


def evaluate_deltas(deltas: list[float]) -> dict:
    if len(deltas) != len(TOPOLOGY_SEEDS) or not all(math.isfinite(x) for x in deltas):
        return {
            "primary_pass": False,
            "candidate_win_count": 0,
            "paired_mean_delta": None,
            "paired_median_delta": None,
            "paired_bootstrap_upper_95": None,
        }
    mean = statistics.fmean(deltas)
    upper = paired_bootstrap_upper(deltas)
    return {
        "primary_pass": mean < 0.0 and upper < 0.0,
        "candidate_win_count": sum(delta < 0.0 for delta in deltas),
        "paired_mean_delta": mean,
        "paired_median_delta": statistics.median(deltas),
        "paired_bootstrap_upper_95": upper,
    }

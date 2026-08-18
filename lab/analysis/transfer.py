"""Short-clock rank/sign diagnostics without four-hour extrapolation."""

from __future__ import annotations

import math
import statistics


def _sign(value: float) -> int:
    return (value > 0) - (value < 0)


def summarize_transfer(pairs: list[dict], *, fractions: tuple[str, ...]) -> dict:
    if not pairs:
        raise ValueError("at least one paired trajectory is required")
    if "1.00" not in fractions:
        raise ValueError("fractions must include the final 1.00 checkpoint")
    final_deltas = [
        float(pair["candidate"]["1.00"]) - float(pair["control"]["1.00"])
        for pair in pairs
    ]
    by_fraction = {}
    for fraction in fractions:
        deltas = [
            float(pair["candidate"][fraction]) - float(pair["control"][fraction])
            for pair in pairs
        ]
        if any(not math.isfinite(delta) for delta in deltas):
            raise ValueError(f"fraction {fraction} contains a non-finite delta")
        agreements = [
            _sign(delta) == _sign(final)
            for delta, final in zip(deltas, final_deltas, strict=True)
        ]
        by_fraction[fraction] = {
            "pair_count": len(deltas),
            "sign_agreement_with_final": sum(agreements) / len(agreements),
            "mean_delta": statistics.fmean(deltas),
        }
    return {
        "analysis_class": "short-clock diagnostic",
        "pair_count": len(pairs),
        "four_hour_prediction": None,
        "fractions": by_fraction,
    }

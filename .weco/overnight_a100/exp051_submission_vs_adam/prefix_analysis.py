"""Diagnostic-only transfer from prefix deltas to final paired outcomes."""

from __future__ import annotations

import statistics


def summarize_prefix_transfer(pairs: list[dict]) -> dict:
    report: dict = {"policy": "diagnostic_only_no_early_stop"}
    fractions = sorted({key for pair in pairs for key in pair["prefix_deltas"]})
    for fraction in fractions:
        prefix = [float(pair["prefix_deltas"][fraction]) for pair in pairs]
        final = [float(pair["final_delta"]) for pair in pairs]
        agree = [
            (left < 0.0) == (right < 0.0)
            for left, right in zip(prefix, final, strict=True)
        ]
        report[fraction] = {
            "sign_agreement": statistics.fmean(agree),
            "mean_prefix_delta": statistics.fmean(prefix),
        }
    return report

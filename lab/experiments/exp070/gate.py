"""Fail-closed paired gates for the four- and eight-topology waves."""

from __future__ import annotations

import math
import statistics

import numpy as np

from .protocol import (
    ALL_TOPOLOGY_SEEDS,
    ARMS,
    BIPOP_ADAM,
    BUDGET_SECONDS,
    CONTROL,
    INITIAL_TOPOLOGY_SEEDS,
    OPTIMIZER_SEED,
)


def _validate(rows: list[dict], source: str) -> tuple[list[int], list[float]]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    by_pair: dict[tuple[int, str], dict] = {}
    for row in rows:
        if row.get("campaign_source_fingerprint") != source:
            raise ValueError("source fingerprint mismatch")
        if row.get("experiment") != "EXP-070-restart-cma-basin-screen":
            raise ValueError("experiment identity mismatch")
        seed, arm = row.get("topology_seed"), row.get("arm")
        if seed not in ALL_TOPOLOGY_SEEDS or arm not in ARMS:
            raise ValueError("task is outside the frozen matrix")
        if row.get("optimizer_seed") != OPTIMIZER_SEED:
            raise ValueError("optimizer seed mismatch")
        if row.get("budget_seconds") != BUDGET_SECONDS:
            raise ValueError("budget mismatch")
        if row.get("status") != "success" or row.get("strict_clock_ok") is not True:
            raise ValueError("row did not complete the strict-clock lifecycle")
        if row.get("preclock_eval_count") != 0:
            raise ValueError("preclock evaluation count must be zero")
        if row.get("retained_finite_feasible") is not True:
            raise ValueError("row did not retain a finite feasible design")
        loss = row.get("best_feasible_loss")
        if isinstance(loss, bool) or not isinstance(loss, (int, float)) or not math.isfinite(loss):
            raise ValueError("best feasible loss must be finite")
        for field in ("base_hash", "fork_state_fingerprint"):
            value = row.get(field)
            if not isinstance(value, str) or len(value) != 64:
                raise ValueError(f"{field} must be SHA-256")
        key = (seed, arm)
        if key in by_pair:
            raise ValueError("duplicate task row")
        by_pair[key] = row
    seeds = sorted({seed for seed, _ in by_pair})
    if len(rows) != 2 * len(seeds) or any((seed, arm) not in by_pair for seed in seeds for arm in ARMS):
        raise ValueError("incomplete paired rows")
    deltas = []
    for seed in seeds:
        control, candidate = by_pair[(seed, CONTROL)], by_pair[(seed, BIPOP_ADAM)]
        if control["base_hash"] != candidate["base_hash"]:
            raise ValueError("paired base hashes differ")
        if control["fork_state_fingerprint"] != candidate["fork_state_fingerprint"]:
            raise ValueError("paired initial-state fingerprints differ")
        diagnostics = candidate.get("algorithm_diagnostics")
        if not isinstance(diagnostics, dict) or diagnostics.get("finite_feasible_elite") is not True:
            raise ValueError("candidate must refine a finite feasible BIPOP elite")
        if not isinstance(diagnostics.get("bipop_evaluations"), int) or diagnostics["bipop_evaluations"] <= 0:
            raise ValueError("candidate must record positive BIPOP evaluations")
        scheduled = diagnostics.get("scheduled_switch_seconds")
        switched = diagnostics.get("switch_scored_seconds")
        if not all(isinstance(value, (int, float)) for value in (scheduled, switched)):
            raise ValueError("candidate must record its BIPOP/Adam clock boundary")
        if switched < scheduled or switched > scheduled + 120.0:
            raise ValueError("candidate BIPOP/Adam boundary exceeds atomic tolerance")
        deltas.append(candidate["best_feasible_loss"] - control["best_feasible_loss"])
    return seeds, deltas


def _bootstrap_upper(deltas: list[float]) -> float:
    values = np.asarray(deltas, dtype=np.float64)
    rng = np.random.default_rng(70070)
    indices = rng.integers(0, len(values), size=(200_000, len(values)))
    return float(np.quantile(values[indices].mean(axis=1), 0.95, method="higher"))


def summarize_pairs(rows: list[dict], source: str) -> dict[str, object]:
    seeds, deltas = _validate(rows, source)
    if seeds not in (list(INITIAL_TOPOLOGY_SEEDS), list(ALL_TOPOLOGY_SEEDS)):
        raise ValueError("rows are not a frozen EXP-070 wave")
    wins = sum(delta < 0 for delta in deltas)
    report: dict[str, object] = {
        "topology_seeds": seeds,
        "candidate_win_count": wins,
        "paired_mean_delta": statistics.fmean(deltas),
        "paired_median_delta": statistics.median(deltas),
        "worst_harm": max(deltas),
        "deltas": deltas,
    }
    if len(seeds) == 4:
        report["decision"] = "stop_futility_0_of_4" if wins == 0 else "extend_to_eight"
        return report
    leave_one_win_out = [
        statistics.fmean(d for index, d in enumerate(deltas) if index != removed)
        for removed, delta in enumerate(deltas)
        if delta < 0
    ]
    upper = _bootstrap_upper(deltas)
    passed = (
        wins >= 5
        and statistics.fmean(deltas) <= -0.25
        and upper < 0
        and bool(leave_one_win_out)
        and max(leave_one_win_out) < 0
        and max(deltas) <= 0.75
    )
    report.update(
        {
            "paired_bootstrap_upper_95": upper,
            "leave_one_win_out_worst_mean": max(leave_one_win_out, default=None),
            "decision": "promote_to_long_horizon" if passed else "reject",
        }
    )
    return report

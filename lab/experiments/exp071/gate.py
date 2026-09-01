"""Fail-closed diagnostic gates for the long pair and conditional replication."""

from __future__ import annotations

import math
import statistics

from .protocol import (
    ALL_TOPOLOGY_SEEDS,
    ARMS,
    CONTROL,
    CONTROL_RESETS,
    DENSE_RESET,
    DENSE_RESETS,
    LONG_SECONDS,
    LONG_TOPOLOGY_SEED,
    OPTIMIZER_SEED,
    REPLICATION_SECONDS,
    REPLICATION_TOPOLOGY_SEED,
)


def _validate(rows: list[dict], source: str) -> list[float]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    by_pair: dict[tuple[int, str], dict] = {}
    for row in rows:
        seed, arm = row.get("topology_seed"), row.get("arm")
        expected_seconds = LONG_SECONDS if seed == LONG_TOPOLOGY_SEED else REPLICATION_SECONDS
        if seed not in ALL_TOPOLOGY_SEEDS or arm not in ARMS:
            raise ValueError("task is outside the frozen matrix")
        checks = {
            "experiment identity": row.get("experiment") == "EXP-071-four-hour-dense-reset",
            "source fingerprint": row.get("campaign_source_fingerprint") == source,
            "optimizer seed": row.get("optimizer_seed") == OPTIMIZER_SEED,
            "budget": row.get("budget_seconds") == expected_seconds,
            "strict clock": row.get("status") == "success" and row.get("strict_clock_ok") is True,
            "preclock": row.get("preclock_eval_count") == 0,
            "finite feasible": row.get("retained_finite_feasible") is True,
        }
        failed = next((name for name, valid in checks.items() if not valid), None)
        if failed:
            raise ValueError(f"{failed} mismatch")
        loss = row.get("best_feasible_loss")
        if isinstance(loss, bool) or not isinstance(loss, (int, float)) or not math.isfinite(loss):
            raise ValueError("best feasible loss must be finite")
        for field in ("base_hash", "fork_state_fingerprint"):
            value = row.get(field)
            if not isinstance(value, str) or len(value) != 64:
                raise ValueError(f"{field} must be SHA-256")
        expected_resets = list(CONTROL_RESETS if arm == CONTROL else DENSE_RESETS)
        diagnostics = row.get("algorithm_diagnostics") or {}
        if diagnostics.get("reset_thresholds") != expected_resets:
            raise ValueError("reset schedule mismatch")
        events = diagnostics.get("reset_events")
        if not isinstance(events, list) or len(events) != len(expected_resets):
            raise ValueError("reset event count mismatch")
        for event, threshold in zip(events, expected_resets, strict=True):
            if not isinstance(event, dict):
                raise ValueError("reset event must be an object")
            scored = event.get("scored_seconds")
            if (
                event.get("threshold") != threshold
                or event.get("reanchored_finite_feasible") is not True
                or not isinstance(scored, (int, float))
                or scored < threshold * expected_seconds
                or scored > threshold * expected_seconds + 120.0
            ):
                raise ValueError("reset event timing mismatch")
        key = (seed, arm)
        if key in by_pair:
            raise ValueError("duplicate task row")
        by_pair[key] = row
    seeds = sorted({seed for seed, _ in by_pair})
    expected_seed_sets = ([LONG_TOPOLOGY_SEED], list(ALL_TOPOLOGY_SEEDS))
    if seeds not in expected_seed_sets or len(rows) != 2 * len(seeds):
        raise ValueError("rows are not a frozen EXP-071 stage")
    deltas = []
    for seed in seeds:
        control, dense = by_pair[(seed, CONTROL)], by_pair[(seed, DENSE_RESET)]
        for field in ("base_hash", "fork_state_fingerprint"):
            if control[field] != dense[field]:
                raise ValueError(f"paired {field} values differ")
        deltas.append(dense["best_feasible_loss"] - control["best_feasible_loss"])
    return deltas


def summarize(rows: list[dict], source: str) -> dict[str, object]:
    deltas = _validate(rows, source)
    result: dict[str, object] = {
        "deltas": deltas,
        "paired_mean_delta": statistics.fmean(deltas),
        "candidate_win_count": sum(delta < 0 for delta in deltas),
        "submission_promotion_authorized": False,
    }
    if len(deltas) == 1:
        result["decision"] = (
            "run_one_hour_replication" if deltas[0] <= -0.10 else "stop_no_meaningful_long_win"
        )
    else:
        passed = all(delta < 0 for delta in deltas) and statistics.fmean(deltas) <= -0.10
        result["decision"] = (
            "retain_for_fresh_topology_breadth" if passed else "reject_dense_reset"
        )
    return result

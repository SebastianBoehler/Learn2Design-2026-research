"""Frozen EXP-082 aggregation and continuation rules."""

from __future__ import annotations

import statistics

from . import protocol


def _validate(rows: list[dict], expected: set[str], source: str, stage: str) -> None:
    ids = {row.get("task_id") for row in rows}
    if ids != expected or len(rows) != len(expected):
        raise ValueError(f"{stage} task matrix is incomplete")
    for row in rows:
        if (
            row.get("status") != "success"
            or row.get("experiment") != protocol.EXPERIMENT
            or row.get("campaign_source_fingerprint") != source
            or row.get("evaluator_fingerprint") != protocol.EXPECTED_EVALUATOR
            or not isinstance(row.get("relay_minus_control"), (int, float))
            or not isinstance(row.get("relay_new_feasible_best"), bool)
        ):
            raise ValueError(f"{stage} contains an invalid task row")


def _metrics(rows: list[dict]) -> dict:
    deltas = [float(row["relay_minus_control"]) for row in rows]
    return {
        "pair_count": len(rows),
        "relay_wins": sum(delta < 0 for delta in deltas),
        "relay_contribution_count": sum(bool(row["relay_new_feasible_best"]) for row in rows),
        "mean_relay_minus_control": statistics.fmean(deltas),
        "median_relay_minus_control": statistics.median(deltas),
        "worst_relay_harm": max(deltas),
        "pairs": [
            {
                "task_id": row["task_id"],
                "topology_seed": row["topology_seed"],
                "optimizer_seed": row["optimizer_seed"],
                "replicate": row.get("replicate", 0),
                "control_best_feasible_loss": row["control_best_feasible_loss"],
                "relay_best_feasible_loss": row["relay_best_feasible_loss"],
                "relay_minus_control": row["relay_minus_control"],
                "relay_new_feasible_best": row["relay_new_feasible_best"],
            }
            for row in rows
        ],
    }


def summarize_stage_a(rows: list[dict], source: str) -> dict:
    expected = {protocol.pair_id(*task) for task in protocol.stage_a_matrix()}
    _validate(rows, expected, source, "stage_a")
    metrics = _metrics(rows)
    continue_campaign = metrics["relay_wins"] > 0 or metrics["relay_contribution_count"] > 0
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "stage_a",
        "status": "complete",
        "campaign_source_fingerprint": source,
        **metrics,
        "continue_campaign": continue_campaign,
        "decision": "continue_to_second_seed" if continue_campaign else "stop_zero_of_four_futility",
        "submission_mutation_authorized": False,
    }


def summarize_short(rows: list[dict], source: str) -> dict:
    expected = {protocol.pair_id(*task) for task in protocol.short_matrix()}
    _validate(rows, expected, source, "short")
    primary = [row for row in rows if row.get("replicate") == 0]
    repeat = [row for row in rows if row.get("replicate") == 1]
    primary_metrics = _metrics(primary)
    all_metrics = _metrics(rows)
    stage_c_eligible = all_metrics["relay_contribution_count"] > 0
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "short-common-state",
        "status": "complete",
        "campaign_source_fingerprint": source,
        "primary": primary_metrics,
        "exact_repeat": _metrics(repeat),
        "all_short_pairs": all_metrics,
        "stage_c_eligible": stage_c_eligible,
        "decision": "run_four_hour_transfer" if stage_c_eligible else "stop_no_relay_contribution",
        "submission_mutation_authorized": False,
    }


def summarize_full(rows: list[dict], source: str) -> dict:
    expected = {protocol.full_id(*task) for task in protocol.full_matrix()}
    _validate(rows, expected, source, "full")
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "four-hour-transfer",
        "status": "complete",
        "campaign_source_fingerprint": source,
        **_metrics(rows),
        "decision": "four_hour_transfer_complete",
        "performance_promotion_authorized": False,
        "submission_mutation_authorized": False,
    }

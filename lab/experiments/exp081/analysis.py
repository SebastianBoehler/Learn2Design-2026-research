"""Fail-closed validation and descriptive M0 summary for EXP-081."""

from __future__ import annotations

import math
from statistics import mean

from . import protocol
from .shared import validate_execution_runtime


def _spread(values: list[float | int]) -> float:
    return float(max(values) - min(values))


def _validate_trace(row: dict) -> None:
    trace = row.get("trace")
    count = row.get("eval_count")
    if not isinstance(trace, list) or not trace or count != len(trace):
        raise ValueError("repeat does not contain one trace row per evaluation")
    elapsed_previous, running_best = -math.inf, math.inf
    for expected_count, event in enumerate(trace, start=1):
        if event.get("eval_count") != expected_count:
            raise ValueError("evaluation trace is not contiguous")
        elapsed = event.get("elapsed_seconds")
        if not isinstance(elapsed, (int, float)) or not math.isfinite(elapsed):
            raise ValueError("evaluation trace contains invalid elapsed time")
        if elapsed < elapsed_previous or elapsed < 0:
            raise ValueError("evaluation trace time is not monotone")
        elapsed_previous = elapsed
        loss = event.get("loss")
        feasible = event.get("feasible") is True
        if loss is not None and (not isinstance(loss, (int, float)) or not math.isfinite(loss)):
            raise ValueError("evaluation trace loss must be finite or null")
        if feasible:
            if loss is None:
                raise ValueError("feasible trace event lacks a finite loss")
            running_best = min(running_best, float(loss))
        expected_best = running_best if math.isfinite(running_best) else None
        if event.get("best_feasible_loss") != expected_best:
            raise ValueError("evaluation trace best-feasible value is inconsistent")
    if trace[-1]["best_feasible_loss"] != row.get("best_feasible_loss"):
        raise ValueError("terminal best-feasible value does not match the trace")


def validate_rows(rows: list[dict], probe: dict, source: str) -> None:
    if len(rows) != len(protocol.REPLICATES):
        raise ValueError("EXP-081 requires exactly three repeat rows")
    indexed = {row.get("replicate"): row for row in rows}
    if set(indexed) != set(protocol.REPLICATES) or len(indexed) != len(rows):
        raise ValueError("EXP-081 repeat identities are incomplete or duplicated")
    common = {
        "experiment": protocol.EXPERIMENT,
        "topology_seed": protocol.TOPOLOGY_SEED,
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "control": protocol.CONTROL,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "probe_runtime_fingerprint": probe["runtime_fingerprint"],
        "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
        "base_hash": protocol.EXPECTED_BASE_HASH,
        "fork_state_fingerprint": protocol.EXPECTED_FORK_STATE,
        "status": "success",
        "strict_clock_ok": True,
        "entry_eval_count": 0,
    }
    for replicate, row in indexed.items():
        expected = common | {"task_id": protocol.task_id(replicate), "replicate": replicate}
        if any(row.get(key) != value for key, value in expected.items()):
            raise ValueError(f"repeat {replicate} violates frozen identity")
        runtime = row.get("runtime_provenance")
        validate_execution_runtime(runtime)
        if row.get("runtime_fingerprint") != runtime.get("runtime_fingerprint"):
            raise ValueError(f"repeat {replicate} runtime provenance is inconsistent")
        if row.get("scored_seconds", 0) < protocol.BUDGET_SECONDS:
            raise ValueError(f"repeat {replicate} ended before 300 scored seconds")
        if row.get("performance_promotion_authorized") is not False:
            raise ValueError("repeat must not authorize performance promotion")
        _validate_trace(row)


def _point(event: dict, replicate: int) -> dict:
    return {
        "replicate": replicate,
        "eval_count": event["eval_count"],
        "elapsed_seconds": event["elapsed_seconds"],
        "best_feasible_loss": event["best_feasible_loss"],
    }


def _comparison(points: list[dict]) -> dict:
    losses = [point["best_feasible_loss"] for point in points]
    if any(loss is None for loss in losses):
        raise ValueError("comparison cutoff lacks a finite feasible value")
    return {
        "repeats": points,
        "mean_best_feasible_loss": mean(float(loss) for loss in losses),
        "best_feasible_loss_spread": _spread([float(loss) for loss in losses]),
        "eval_count_spread": _spread([point["eval_count"] for point in points]),
        "elapsed_seconds_spread": _spread([point["elapsed_seconds"] for point in points]),
    }


def summarize_rows(rows: list[dict], probe: dict, source: str) -> dict:
    validate_rows(rows, probe, source)
    rows = sorted(rows, key=lambda row: row["replicate"])
    equal_clock = []
    for row in rows:
        eligible = [event for event in row["trace"] if event["elapsed_seconds"] <= protocol.BUDGET_SECONDS]
        if not eligible:
            raise ValueError("repeat has no evaluation at or before the 300-second cutoff")
        equal_clock.append(_point(eligible[-1], row["replicate"]))
    common_count = min(row["eval_count"] for row in rows)
    common_evaluations = [_point(row["trace"][common_count - 1], row["replicate"]) for row in rows]
    terminal = [_point(row["trace"][-1], row["replicate"]) for row in rows]
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "complete",
        "campaign_source_fingerprint": source,
        "probe_runtime_fingerprint": probe["runtime_fingerprint"],
        "repeat_runtime_fingerprints": [
            {"replicate": row["replicate"], "runtime_fingerprint": row["runtime_fingerprint"]}
            for row in rows
        ],
        "all_repeats_match_probe_runtime": all(
            row["runtime_fingerprint"] == probe["runtime_fingerprint"] for row in rows
        ),
        "evaluator_fingerprint": probe["evaluator_fingerprint"],
        "base_hash": probe["base_hash"],
        "fork_state_fingerprint": probe["fork_state_fingerprint"],
        "equal_clock": {
            "cutoff_seconds": protocol.BUDGET_SECONDS,
            "selection_rule": "latest_evaluation_with_elapsed_seconds_lte_cutoff",
        }
        | _comparison(equal_clock),
        "common_evaluation_count": {
            "eval_count": common_count,
            "selection_rule": "minimum_terminal_count_then_exact_scalar_event",
        }
        | _comparison(common_evaluations),
        "terminal_overshoot_descriptive_only": _comparison(terminal),
        "decision": protocol.DECISION,
        "interpretation": "descriptive repeat calibration; no arm ranking or promotion",
        "performance_promotion_authorized": False,
        "e1_launch_authorized": False,
        "submission_mutation_authorized": False,
    }

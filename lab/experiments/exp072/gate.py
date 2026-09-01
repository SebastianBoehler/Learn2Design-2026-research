"""Fail-closed staged gates for EXP-072."""

from __future__ import annotations

import math
import statistics

from . import protocol


def _validate_source(source: str) -> None:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")


def _validate_rows(
    rows: list[dict], source: str, seeds: tuple[int, ...], arms: tuple[str, ...]
) -> dict[tuple[int, str], dict]:
    _validate_source(source)
    expected = {(seed, arm) for seed in seeds for arm in arms}
    by_task: dict[tuple[int, str], dict] = {}
    for row in rows:
        seed, arm = row.get("topology_seed"), row.get("arm")
        key = (seed, arm)
        if key not in expected or key in by_task:
            raise ValueError("row is duplicate or outside the frozen matrix")
        checks = (
            (row.get("campaign_source_fingerprint") == source, "source fingerprint"),
            (row.get("experiment") == protocol.EXPERIMENT, "experiment identity"),
            (row.get("stage") == protocol.stage_for_seed(seed), "stage identity"),
            (row.get("optimizer_seed") == protocol.OPTIMIZER_SEED, "optimizer seed"),
            (row.get("budget_seconds") == protocol.task_seconds(seed), "budget"),
            (row.get("status") == "success", "lifecycle"),
            (row.get("strict_clock_ok") is True, "strict clock"),
            (row.get("preclock_eval_count") == 0, "preclock evaluation"),
            (row.get("retained_finite_feasible") is True, "finite feasible archive"),
        )
        for valid, label in checks:
            if not valid:
                raise ValueError(f"{label} mismatch")
        loss = row.get("best_feasible_loss")
        if isinstance(loss, bool) or not isinstance(loss, (int, float)) or not math.isfinite(loss):
            raise ValueError("best feasible loss must be finite")
        if not isinstance(row.get("eval_count"), int) or row["eval_count"] <= 0:
            raise ValueError("evaluation count must be positive")
        for field in ("base_hash", "fork_state_fingerprint"):
            value = row.get(field)
            if not isinstance(value, str) or len(value) != 64:
                raise ValueError(f"{field} must be SHA-256")
        _validate_diagnostics(row)
        by_task[key] = row
    if set(by_task) != expected:
        raise ValueError("incomplete frozen task matrix")
    for seed in seeds:
        control = by_task[(seed, protocol.CONTROL)]
        for arm in arms:
            candidate = by_task[(seed, arm)]
            if candidate["base_hash"] != control["base_hash"]:
                raise ValueError("paired base hashes differ")
            if candidate["fork_state_fingerprint"] != control["fork_state_fingerprint"]:
                raise ValueError("paired initial-state fingerprints differ")
    return by_task


def _validate_diagnostics(row: dict) -> None:
    diagnostics = row.get("algorithm_diagnostics")
    if not isinstance(diagnostics, dict) or diagnostics.get("finite_feasible_elite") is not True:
        raise ValueError("algorithm diagnostics lack finite feasible elite")
    expected_population = 1 if row["arm"] == protocol.CONTROL else protocol.POPULATION_SIZE
    if diagnostics.get("population_size") != expected_population:
        raise ValueError("population size mismatch")
    if diagnostics.get("reset_thresholds") != list(protocol.RESET_THRESHOLDS):
        raise ValueError("reset schedule mismatch")
    events = diagnostics.get("reset_events")
    if not isinstance(events, list) or [event.get("threshold") for event in events] != list(protocol.RESET_THRESHOLDS):
        raise ValueError("reset events mismatch")
    tolerance = 120.0
    for event, threshold in zip(events, protocol.RESET_THRESHOLDS, strict=True):
        elapsed = event.get("scored_seconds")
        if not isinstance(elapsed, (int, float)) or not (
            threshold * row["budget_seconds"] <= elapsed <= threshold * row["budget_seconds"] + tolerance
        ):
            raise ValueError("reset event exceeds atomic tolerance")
        if not isinstance(event.get("reanchored_chain_count"), int) or event["reanchored_chain_count"] < 1:
            raise ValueError("reset event retained no feasible chain")
    restarts = diagnostics.get("restart_events")
    if row["arm"] == protocol.PARALLEL_RESTART and not isinstance(restarts, list):
        raise ValueError("restart candidate lacks event ledger")


def _candidate_report(by_task: dict, seeds: tuple[int, ...], candidate: str) -> dict:
    deltas, ratios = [], []
    for seed in seeds:
        control, challenger = by_task[(seed, protocol.CONTROL)], by_task[(seed, candidate)]
        deltas.append(challenger["best_feasible_loss"] - control["best_feasible_loss"])
        ratios.append(challenger["eval_count"] / control["eval_count"])
    return {
        "deltas": deltas,
        "wins": sum(delta < 0 for delta in deltas),
        "mean_delta": statistics.fmean(deltas),
        "worst_harm": max(deltas),
        "throughput_ratios": ratios,
        "minimum_throughput_ratio": min(ratios),
    }


def summarize_stage_a(rows: list[dict], source: str) -> dict[str, object]:
    seeds = protocol.DIAGNOSTIC_TOPOLOGY_SEEDS
    by_task = _validate_rows(rows, source, seeds, protocol.ARMS)
    reports = {candidate: _candidate_report(by_task, seeds, candidate) for candidate in protocol.CANDIDATES}
    eligible = [
        candidate
        for candidate, report in reports.items()
        if report["wins"] >= 1
        and report["mean_delta"] < 0
        and report["worst_harm"] <= protocol.STAGE_A_MAX_HARM
        and report["minimum_throughput_ratio"] >= protocol.MIN_THROUGHPUT_RATIO
    ]
    selected = min(eligible, key=lambda candidate: (reports[candidate]["mean_delta"], candidate)) if eligible else None
    return {
        "stage": "A",
        "candidate_reports": reports,
        "selected_candidate": selected,
        "decision": "run_stage_b" if selected else "stop_stage_a",
        "submission_promotion_authorized": False,
    }


def summarize_stage_b(rows: list[dict], source: str, candidate: str) -> dict[str, object]:
    if candidate not in protocol.CANDIDATES:
        raise ValueError("candidate is outside EXP-072")
    seeds, arms = protocol.FRESH_TOPOLOGY_SEEDS, (protocol.CONTROL, candidate)
    report = _candidate_report(_validate_rows(rows, source, seeds, arms), seeds, candidate)
    leave_one_out = [
        statistics.fmean(value for index, value in enumerate(report["deltas"]) if index != removed)
        for removed in range(len(report["deltas"]))
    ]
    passed = (
        report["wins"] >= 3
        and report["mean_delta"] <= protocol.STAGE_B_MEAN_DELTA
        and report["worst_harm"] <= protocol.STAGE_B_MAX_HARM
        and max(leave_one_out) < 0
        and report["minimum_throughput_ratio"] >= protocol.MIN_THROUGHPUT_RATIO
    )
    return report | {
        "stage": "B",
        "selected_candidate": candidate,
        "leave_one_out_worst_mean": max(leave_one_out),
        "decision": "run_stage_c" if passed else "stop_stage_b",
        "submission_promotion_authorized": False,
    }


def summarize_stage_c(rows: list[dict], source: str, candidate: str) -> dict[str, object]:
    if candidate not in protocol.CANDIDATES:
        raise ValueError("candidate is outside EXP-072")
    seeds, arms = protocol.REPLICATION_TOPOLOGY_SEEDS, (protocol.CONTROL, candidate)
    report = _candidate_report(_validate_rows(rows, source, seeds, arms), seeds, candidate)
    retained = report["wins"] == 1 and report["minimum_throughput_ratio"] >= protocol.MIN_THROUGHPUT_RATIO
    return report | {
        "stage": "C",
        "selected_candidate": candidate,
        "decision": ("retain_for_separately_approved_four_hour_confirmation" if retained else "reject_after_stage_c"),
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
    }

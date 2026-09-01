"""Fail-closed gate for the EXP-073 population-scaling screen."""

from __future__ import annotations

import math
import statistics

from . import protocol


def _validate_row(row: dict, source: str) -> tuple[int, str]:
    seed, arm = row.get("topology_seed"), row.get("arm")
    key = (seed, arm)
    if seed not in protocol.TOPOLOGY_SEEDS or arm not in protocol.ARMS:
        raise ValueError("row is outside the frozen task matrix")
    checks = (
        (row.get("campaign_source_fingerprint") == source, "source fingerprint"),
        (row.get("experiment") == protocol.EXPERIMENT, "experiment identity"),
        (row.get("stage") == "population_scaling_screen", "stage identity"),
        (row.get("optimizer_seed") == protocol.OPTIMIZER_SEED, "optimizer seed"),
        (row.get("budget_seconds") == protocol.BUDGET_SECONDS, "budget"),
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
    return key


def _validate_diagnostics(row: dict) -> None:
    diagnostics = row.get("algorithm_diagnostics")
    population = protocol.population_for_arm(row["arm"])
    if not isinstance(diagnostics, dict) or diagnostics.get("finite_feasible_elite") is not True:
        raise ValueError("algorithm diagnostics lack finite feasible elite")
    if diagnostics.get("population_size") != population:
        raise ValueError("population size mismatch")
    if diagnostics.get("reset_thresholds") != list(protocol.RESET_THRESHOLDS):
        raise ValueError("reset schedule mismatch")
    if diagnostics.get("restart_events") != []:
        raise ValueError("dynamic restart events are forbidden")
    events = diagnostics.get("reset_events")
    if not isinstance(events, list) or [event.get("threshold") for event in events] != list(
        protocol.RESET_THRESHOLDS
    ):
        raise ValueError("reset events mismatch")
    for event, threshold in zip(events, protocol.RESET_THRESHOLDS, strict=True):
        elapsed = event.get("scored_seconds")
        if not isinstance(elapsed, (int, float)) or not (
            threshold * protocol.BUDGET_SECONDS <= elapsed <= threshold * protocol.BUDGET_SECONDS + 120
        ):
            raise ValueError("reset event exceeds atomic tolerance")
        count = event.get("reanchored_chain_count")
        if not isinstance(count, int) or not 1 <= count <= population:
            raise ValueError("reset event retained no valid chain count")


def summarize(rows: list[dict], source: str) -> dict[str, object]:
    if len(source) != 64 or any(character not in "0123456789abcdef" for character in source):
        raise ValueError("source must be lowercase SHA-256")
    expected = {(seed, arm) for seed in protocol.TOPOLOGY_SEEDS for arm in protocol.ARMS}
    by_task = {}
    for row in rows:
        key = _validate_row(row, source)
        if key in by_task:
            raise ValueError("duplicate frozen task")
        by_task[key] = row
    if set(by_task) != expected:
        raise ValueError("incomplete frozen task matrix")
    baseline = protocol.arm_for_population(8)
    reports = {}
    for arm in protocol.ARMS[1:]:
        deltas, evaluation_gains = [], []
        for seed in protocol.TOPOLOGY_SEEDS:
            reference, candidate = by_task[(seed, baseline)], by_task[(seed, arm)]
            if candidate["base_hash"] != reference["base_hash"]:
                raise ValueError("paired base hashes differ")
            if candidate["fork_state_fingerprint"] != reference["fork_state_fingerprint"]:
                raise ValueError("paired initial-state fingerprints differ")
            deltas.append(candidate["best_feasible_loss"] - reference["best_feasible_loss"])
            evaluation_gains.append(candidate["eval_count"] - reference["eval_count"])
        reports[arm] = {
            "deltas": deltas,
            "wins": sum(delta < 0 for delta in deltas),
            "mean_delta": statistics.fmean(deltas),
            "worst_harm": max(deltas),
            "evaluation_gains": evaluation_gains,
            "evaluation_count_improved_on_all_topologies": all(gain > 0 for gain in evaluation_gains),
        }
    eligible = [
        arm
        for arm, report in reports.items()
        if report["evaluation_count_improved_on_all_topologies"]
        and report["wins"] >= 1
        and report["mean_delta"] < 0
        and report["worst_harm"] <= 0.75
    ]
    selected = min(eligible, key=lambda arm: (reports[arm]["mean_delta"], arm)) if eligible else None
    return {
        "stage": "population_scaling_screen",
        "baseline_arm": baseline,
        "arm_reports": reports,
        "selected_arm": selected,
        "decision": f"retain_{selected.split('-', 1)[0]}_for_follow_up" if selected else "stop_scaling",
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
    }

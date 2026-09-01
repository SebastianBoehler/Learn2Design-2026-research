"""Fail-closed recovery and scaling gates for EXP-074."""

from __future__ import annotations

import math
import statistics

from lab.experiments.exp072 import protocol as exp072_protocol

from . import protocol


def _valid_sha(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(character in "0123456789abcdef" for character in value)


def _validate_diagnostics(row: dict, population: int) -> None:
    diagnostics = row.get("algorithm_diagnostics")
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
            threshold * row["budget_seconds"] <= elapsed <= threshold * row["budget_seconds"] + 120
        ):
            raise ValueError("reset event exceeds atomic tolerance")
        count = event.get("reanchored_chain_count")
        if not isinstance(count, int) or not 1 <= count <= population:
            raise ValueError("reset event retained no valid chain count")


def _validate_task_row(row: dict, source: str) -> tuple[int, str]:
    seed, arm, stage = row.get("topology_seed"), row.get("arm"), row.get("stage")
    if stage == protocol.RECOVERY_STAGE:
        population = 1 if arm == protocol.CONTROL else 8
        expected = (
            seed == protocol.RECOVERY_TOPOLOGY_SEED
            and row.get("optimizer_seed") == protocol.RECOVERY_OPTIMIZER_SEED
            and arm in (protocol.CONTROL, protocol.PARALLEL8)
            and row.get("budget_seconds") == protocol.RECOVERY_SECONDS
        )
    elif stage == protocol.SCALING_STAGE:
        population = protocol.population_for_arm(arm)
        expected = (
            seed in protocol.SCALING_TOPOLOGY_SEEDS
            and row.get("optimizer_seed") == protocol.SCALING_OPTIMIZER_SEED
            and row.get("budget_seconds") == protocol.SCALING_SECONDS
        )
    else:
        raise ValueError("stage identity mismatch")
    checks = (
        (expected, "task matrix"),
        (row.get("experiment") == protocol.EXPERIMENT, "experiment identity"),
        (row.get("campaign_source_fingerprint") == source, "source fingerprint"),
        (
            row.get("scientific_source_fingerprint") == protocol.scientific_source_for_stage(stage),
            "scientific source fingerprint",
        ),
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
    if not _valid_sha(row.get("base_hash")) or not _valid_sha(row.get("fork_state_fingerprint")):
        raise ValueError("base and fork identities must be SHA-256")
    _validate_diagnostics(row, population)
    return seed, arm


def _validate_inherited_control(row: dict) -> None:
    checks = (
        (row.get("experiment") == exp072_protocol.EXPERIMENT, "inherited experiment"),
        (row.get("stage") == "B", "inherited stage"),
        (row.get("topology_seed") == protocol.RECOVERY_TOPOLOGY_SEED, "inherited topology"),
        (row.get("optimizer_seed") == protocol.RECOVERY_OPTIMIZER_SEED, "inherited optimizer seed"),
        (row.get("arm") == protocol.CONTROL, "inherited arm"),
        (row.get("budget_seconds") == protocol.RECOVERY_SECONDS, "inherited budget"),
        (row.get("campaign_source_fingerprint") == protocol.EXP072_SOURCE, "inherited source"),
        (row.get("status") == "success", "inherited lifecycle"),
        (row.get("strict_clock_ok") is True, "inherited clock"),
        (row.get("preclock_eval_count") == 0, "inherited preclock evaluation"),
        (row.get("retained_finite_feasible") is True, "inherited feasible archive"),
    )
    for valid, label in checks:
        if not valid:
            raise ValueError(f"{label} mismatch")
    if not _valid_sha(row.get("base_hash")) or not _valid_sha(row.get("fork_state_fingerprint")):
        raise ValueError("inherited base and fork identities must be SHA-256")


def recovery_gate(candidate: dict, control: dict, source: str, inherited_control: bool) -> dict[str, object]:
    _validate_task_row(candidate, source)
    if candidate["arm"] != protocol.PARALLEL8:
        raise ValueError("recovery candidate arm mismatch")
    if inherited_control:
        _validate_inherited_control(control)
    else:
        _validate_task_row(control, source)
    if candidate["base_hash"] != control["base_hash"]:
        raise ValueError("paired base hashes differ")
    if candidate["fork_state_fingerprint"] != control["fork_state_fingerprint"]:
        raise ValueError("paired initial-state fork fingerprints differ")
    delta = candidate["best_feasible_loss"] - control["best_feasible_loss"]
    ratio = candidate["eval_count"] / control["eval_count"]
    passed = delta <= protocol.DIRECT_PASS_DELTA and ratio >= protocol.MIN_THROUGHPUT_RATIO
    if passed:
        decision = "run_population_scaling"
    elif inherited_control and not (
        delta >= protocol.DIRECT_STOP_HARM and ratio >= protocol.MIN_THROUGHPUT_RATIO
    ):
        decision = "run_matched_control"
    else:
        decision = "stop_recovery"
    return {
        "stage": protocol.RECOVERY_STAGE,
        "comparison": "inherited_control" if inherited_control else "matched_control",
        "delta": delta,
        "throughput_ratio": ratio,
        "decision": decision,
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
    }


def scaling_gate(rows: list[dict], source: str) -> dict[str, object]:
    expected = {(seed, arm) for seed in protocol.SCALING_TOPOLOGY_SEEDS for arm in protocol.SCALING_ARMS}
    by_task = {}
    for row in rows:
        key = _validate_task_row(row, source)
        if key not in expected or key in by_task:
            raise ValueError("row is duplicate or outside the scaling matrix")
        by_task[key] = row
    if set(by_task) != expected:
        raise ValueError("incomplete scaling matrix")
    baseline, reports = protocol.arm_for_population(8), {}
    for arm in protocol.SCALING_ARMS[1:]:
        deltas, gains = [], []
        for seed in protocol.SCALING_TOPOLOGY_SEEDS:
            reference, candidate = by_task[(seed, baseline)], by_task[(seed, arm)]
            if candidate["base_hash"] != reference["base_hash"]:
                raise ValueError("paired base hashes differ")
            if candidate["fork_state_fingerprint"] != reference["fork_state_fingerprint"]:
                raise ValueError("paired initial-state fork fingerprints differ")
            deltas.append(candidate["best_feasible_loss"] - reference["best_feasible_loss"])
            gains.append(candidate["eval_count"] - reference["eval_count"])
        reports[arm] = {
            "deltas": deltas,
            "wins": sum(delta < 0 for delta in deltas),
            "mean_delta": statistics.fmean(deltas),
            "worst_harm": max(deltas),
            "evaluation_gains": gains,
            "evaluation_count_improved_on_all_topologies": all(gain > 0 for gain in gains),
        }
    eligible = [
        arm
        for arm, report in reports.items()
        if report["evaluation_count_improved_on_all_topologies"]
        and report["wins"] >= 1
        and report["mean_delta"] < 0
        and report["worst_harm"] <= protocol.SCALING_MAX_HARM
    ]
    selected = min(eligible, key=lambda arm: (reports[arm]["mean_delta"], arm)) if eligible else None
    return {
        "stage": protocol.SCALING_STAGE,
        "baseline_arm": baseline,
        "arm_reports": reports,
        "selected_arm": selected,
        "decision": f"retain_{selected.split('-', 1)[0]}_for_follow_up" if selected else "stop_scaling",
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
    }

"""Fail-closed replicated loss, throughput, identity, and repeat gate."""

from __future__ import annotations

import statistics

from . import protocol
from .validation import _sha, validate_row as _validate_row


def _pair(by_task: dict, topology_seed: int, optimizer_seed: int, replicate: int) -> tuple[dict, dict]:
    control = by_task[(topology_seed, optimizer_seed, replicate, protocol.CONTROL)]
    candidate = by_task[(topology_seed, optimizer_seed, replicate, protocol.PARALLEL)]
    for field in ("base_hash", "fork_state_fingerprint"):
        if control[field] != candidate[field]:
            raise ValueError(f"paired {field} mismatch")
    return control, candidate


def summarize(
    rows: list[dict],
    source: str,
    runtime_fingerprint: str,
    evaluator_fingerprint: str,
    task_identities: dict[tuple[int, int], dict],
) -> dict[str, object]:
    _sha(source, "campaign source")
    _sha(runtime_fingerprint, "runtime fingerprint")
    _sha(evaluator_fingerprint, "evaluator fingerprint")
    expected = set(protocol.ordered_tasks())
    by_task = {}
    for row in rows:
        identity = task_identities.get((row.get("topology_seed"), row.get("optimizer_seed")))
        if not isinstance(identity, dict):
            raise ValueError("row lacks a probe-bound task identity")
        key = _validate_row(
            row,
            source,
            runtime_fingerprint,
            evaluator_fingerprint,
            expected_base=identity.get("base_hash"),
            expected_fork=identity.get("fork_state_fingerprint"),
        )
        if key in by_task:
            raise ValueError("duplicate frozen task")
        by_task[key] = row
    if set(by_task) != expected:
        raise ValueError("incomplete frozen EXP-075 matrix")

    deltas, throughput, pair_rows = [], [], []
    topology_deltas = {seed: [] for seed in protocol.TOPOLOGY_SEEDS}
    for topology_seed in protocol.TOPOLOGY_SEEDS:
        for optimizer_seed in protocol.OPTIMIZER_SEEDS:
            control, candidate = _pair(by_task, topology_seed, optimizer_seed, protocol.PRIMARY_REPLICATE)
            delta = candidate["best_feasible_loss"] - control["best_feasible_loss"]
            ratio = candidate["eval_count"] / control["eval_count"]
            deltas.append(delta)
            throughput.append(ratio)
            topology_deltas[topology_seed].append(delta)
            pair_rows.append(
                {
                    "topology_seed": topology_seed,
                    "optimizer_seed": optimizer_seed,
                    "delta": delta,
                    "throughput_ratio": ratio,
                }
            )
    topology_means = {str(seed): statistics.fmean(values) for seed, values in topology_deltas.items()}
    robust = (
        sum(delta < 0 for delta in deltas) >= protocol.MIN_PRIMARY_WINS
        and statistics.median(deltas) <= protocol.MAX_MEDIAN_DELTA
        and sum(value < 0 for value in topology_means.values()) >= protocol.MIN_TOPOLOGY_MEAN_WINS
    )
    harm_ok = max(deltas) <= protocol.MAX_WORST_HARM

    repeat_control, repeat_candidate = _pair(by_task, *protocol.EXACT_REPEAT)
    primary_control, primary_candidate = _pair(
        by_task, protocol.EXACT_REPEAT[0], protocol.EXACT_REPEAT[1], protocol.PRIMARY_REPLICATE
    )
    primary_delta = primary_candidate["best_feasible_loss"] - primary_control["best_feasible_loss"]
    repeat_delta = repeat_candidate["best_feasible_loss"] - repeat_control["best_feasible_loss"]
    repeat_throughput = repeat_candidate["eval_count"] / repeat_control["eval_count"]
    arm_spreads = {
        protocol.CONTROL: abs(repeat_control["best_feasible_loss"] - primary_control["best_feasible_loss"]),
        protocol.PARALLEL: abs(repeat_candidate["best_feasible_loss"] - primary_candidate["best_feasible_loss"]),
    }
    repeat_consistent = (
        primary_delta < 0
        and repeat_delta < 0
        and abs(repeat_delta - primary_delta) <= protocol.MAX_REPEAT_DELTA_SPREAD
        and max(arm_spreads.values()) <= protocol.MAX_REPEAT_ARM_SPREAD
    )
    throughput_ok = min([*throughput, repeat_throughput]) >= protocol.MIN_THROUGHPUT_RATIO
    passed = robust and harm_ok and throughput_ok and repeat_consistent
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "replicated_fresh_topology_gate",
        "campaign_source_fingerprint": source,
        "runtime_fingerprint": runtime_fingerprint,
        "evaluator_fingerprint": evaluator_fingerprint,
        "primary_pairs": pair_rows,
        "primary_wins": sum(delta < 0 for delta in deltas),
        "primary_median_delta": statistics.median(deltas),
        "primary_mean_delta": statistics.fmean(deltas),
        "primary_worst_harm": max(deltas),
        "topology_mean_deltas": topology_means,
        "minimum_throughput_ratio": min([*throughput, repeat_throughput]),
        "repeat": {
            "primary_delta": primary_delta,
            "repeat_delta": repeat_delta,
            "delta_spread": abs(repeat_delta - primary_delta),
            "arm_loss_spreads": arm_spreads,
            "throughput_ratio": repeat_throughput,
            "consistent": repeat_consistent,
        },
        "gate_checks": {
            "robust_loss_improvement": robust,
            "bounded_worst_harm": harm_ok,
            "throughput": throughput_ok,
            "exact_repeat": repeat_consistent,
        },
        "decision": "retain_parallel8_for_future_long_gate" if passed else "stop_parallel8_family",
        "fresh_topology_launch_authorized": False,
        "four_hour_launch_authorized": False,
        "population_scaling_authorized": False,
        "submission_promotion_authorized": False,
    }

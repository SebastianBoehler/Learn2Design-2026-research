"""Frozen Stage-A loss/repeat gate and Stage-B throughput profile."""

from __future__ import annotations

import math
import statistics

from . import protocol


def _key(row: dict) -> tuple[int, int, int, str, int]:
    return (
        row.get("topology_seed"),
        row.get("optimizer_seed"),
        row.get("replicate"),
        row.get("arm"),
        row.get("population_size"),
    )


def _loss(row: dict) -> float:
    value = row.get("best_feasible_loss")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("best feasible loss must be finite")
    if row.get("retained_finite_feasible") is not True:
        raise ValueError("row did not retain a finite feasible point")
    return float(value)


def _index_exact(rows: list[dict], expected: set[tuple]) -> dict[tuple, dict]:
    indexed: dict[tuple, dict] = {}
    for row in rows:
        key = _key(row)
        if key in indexed:
            raise ValueError("duplicate frozen task")
        indexed[key] = row
        _loss(row)
        evaluations = row.get("eval_count")
        if isinstance(evaluations, bool) or not isinstance(evaluations, int) or evaluations <= 0:
            raise ValueError("evaluation count must be positive")
        recorded = row.get("recorded_eval_count")
        if isinstance(recorded, bool) or not isinstance(recorded, int) or not 0 < recorded <= evaluations:
            raise ValueError("recorded evaluation count must be positive and strict-clock admitted")
    if set(indexed) != expected:
        raise ValueError("incomplete or unexpected frozen task matrix")
    return indexed


def _row(by_task: dict[tuple, dict], state: tuple[int, int, int], arm: str) -> dict:
    return by_task[(*state, arm, 1)]


def _effect(by_task: dict[tuple, dict], candidate: str, reference: str, max_mean_delta: float) -> dict[str, object]:
    primary_deltas = [
        _loss(_row(by_task, state, candidate)) - _loss(_row(by_task, state, reference))
        for state in protocol.PRIMARY_STATES
    ]
    primary_state = protocol.PRIMARY_STATES[0]
    primary_delta = primary_deltas[0]
    repeat_delta = _loss(_row(by_task, protocol.EXACT_REPEAT, candidate)) - _loss(
        _row(by_task, protocol.EXACT_REPEAT, reference)
    )
    arm_spreads = {
        reference: abs(
            _loss(_row(by_task, protocol.EXACT_REPEAT, reference)) - _loss(_row(by_task, primary_state, reference))
        ),
        candidate: abs(
            _loss(_row(by_task, protocol.EXACT_REPEAT, candidate)) - _loss(_row(by_task, primary_state, candidate))
        ),
    }
    primary_mean = statistics.fmean(primary_deltas)
    passed = (
        all(delta < 0 for delta in primary_deltas)
        and primary_mean <= max_mean_delta
        and primary_delta < 0
        and repeat_delta < 0
    )
    return {
        "candidate": candidate,
        "reference": reference,
        "primary_deltas": primary_deltas,
        "primary_mean_delta": primary_mean,
        "primary_worst_harm": max(primary_deltas),
        "repeat": {
            "primary_delta": primary_delta,
            "repeat_delta": repeat_delta,
            "delta_spread": abs(repeat_delta - primary_delta),
            "arm_loss_spreads": arm_spreads,
            "direction_consistent": primary_delta < 0 and repeat_delta < 0,
        },
        "passed": passed,
    }


def summarize_stage_a(rows: list[dict]) -> dict[str, object]:
    """Select the p1 NAAdam family or stop before the population profile."""
    expected = set(protocol.ordered_stage_a_tasks())
    by_task = _index_exact(rows, expected)
    naadam = _effect(
        by_task,
        protocol.NAADAM,
        protocol.CONTROL,
        protocol.SELECTED_MAX_MEAN_DELTA,
    )
    reset = _effect(
        by_task,
        protocol.RESET_NAADAM,
        protocol.NAADAM,
        protocol.RESET_MAX_MEAN_DELTA,
    )
    selected = protocol.RESET_NAADAM if reset["passed"] else protocol.NAADAM
    selected_gate = _effect(
        by_task,
        selected,
        protocol.CONTROL,
        protocol.SELECTED_MAX_MEAN_DELTA,
    )
    passed = bool(selected_gate["passed"])
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "A",
        "public_naadam_vs_control": naadam,
        "reset_increment": reset,
        "selected_arm": selected if passed else None,
        "selected_vs_control": selected_gate,
        "decision": "run_stage_b" if passed else "stop_naadam_family",
        "stage_b_authorized": passed,
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
        "codabench_mutation_authorized": False,
    }


def summarize_stage_b(stage_a_rows: list[dict], population_rows: list[dict], selected_arm: str) -> dict[str, object]:
    """Profile p2/p4/p8 throughput without treating one-state loss as promotion evidence."""
    stage_a = summarize_stage_a(stage_a_rows)
    if not stage_a["stage_b_authorized"] or stage_a["selected_arm"] != selected_arm:
        raise ValueError("Stage B family was not selected by the frozen Stage A gate")
    expected = set(protocol.ordered_stage_b_tasks(selected_arm))
    by_task = _index_exact(population_rows, expected)
    primary = _row(
        _index_exact(stage_a_rows, set(protocol.ordered_stage_a_tasks())),
        protocol.STAGE_B_STATE,
        selected_arm,
    )
    repeated = _row(
        _index_exact(stage_a_rows, set(protocol.ordered_stage_a_tasks())),
        protocol.EXACT_REPEAT,
        selected_arm,
    )
    reference_evaluations = max(primary["recorded_eval_count"], repeated["recorded_eval_count"])
    profiles, eligible = {}, []
    for task in protocol.ordered_stage_b_tasks(selected_arm):
        population = task[4]
        row = by_task[task]
        evaluations = row["recorded_eval_count"]
        scored_seconds = float(row["scored_seconds"])
        feasible_fraction = float(row["feasible_fraction"])
        if not math.isfinite(scored_seconds) or scored_seconds <= 0:
            raise ValueError("scored seconds must be finite and positive")
        if not math.isfinite(feasible_fraction) or not 0 <= feasible_fraction <= 1:
            raise ValueError("feasible fraction must be between zero and one")
        ratio = evaluations / reference_evaluations
        qualifies = ratio >= protocol.MIN_THROUGHPUT_RATIO
        if qualifies:
            eligible.append(population)
        profiles[str(population)] = {
            "eval_count": evaluations,
            "internal_eval_count": row["eval_count"],
            "evaluations_per_scored_second": evaluations / scored_seconds,
            "throughput_ratio": ratio,
            "generations": evaluations // population,
            "evaluations_per_chain": evaluations / population,
            "feasible_fraction": feasible_fraction,
            "retained_finite_feasible": row["retained_finite_feasible"],
            "best_feasible_loss": _loss(row),
            "loss_delta_vs_primary_p1": _loss(row) - _loss(primary),
            "loss_is_descriptive_only": True,
            "future_candidate_eligible": qualifies,
        }
    selected_population = min(eligible) if eligible else None
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "B",
        "selected_arm": selected_arm,
        "p1_reference_eval_count": reference_evaluations,
        "profiles": profiles,
        "selected_population": selected_population,
        "decision": (
            f"nominate_p{selected_population}_for_exp077"
            if selected_population is not None
            else "stop_population_scaling"
        ),
        "loss_promotion_authorized": False,
        "four_hour_launch_authorized": False,
        "submission_promotion_authorized": False,
        "p16_p32_authorized": False,
    }

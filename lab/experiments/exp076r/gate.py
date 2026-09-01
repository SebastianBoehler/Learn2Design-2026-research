"""Frozen Stage-A loss/repeat gate and Stage-B throughput profile."""

import math
import statistics

from . import protocol


def _key(row: dict) -> tuple:
    return (row.get("topology_seed"), row.get("optimizer_seed"), row.get("replicate"),
            row.get("arm"), row.get("population_size"))


def _loss(row: dict) -> float:
    value = row.get("best_feasible_loss")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("best feasible loss must be finite")
    if row.get("retained_finite_feasible") is not True:
        raise ValueError("row did not retain a finite feasible point")
    return float(value)


def _index(rows: list[dict], expected: set[tuple]) -> dict[tuple, dict]:
    indexed = {}
    for row in rows:
        key = _key(row)
        if key in indexed:
            raise ValueError("duplicate frozen task")
        indexed[key] = row
        _loss(row)
        evaluations, recorded = row.get("eval_count"), row.get("recorded_eval_count")
        if (isinstance(evaluations, bool) or not isinstance(evaluations, int) or evaluations <= 0
                or isinstance(recorded, bool) or not isinstance(recorded, int)
                or not 0 < recorded <= evaluations):
            raise ValueError("evaluation counts are invalid")
    if set(indexed) != expected:
        raise ValueError("incomplete or unexpected frozen task matrix")
    return indexed


def _row(indexed: dict, state: tuple[int, int, int], arm: str) -> dict:
    return indexed[(*state, arm, 1)]


def _effect(indexed: dict, candidate: str, reference: str, threshold: float) -> dict:
    deltas = [_loss(_row(indexed, state, candidate)) - _loss(_row(indexed, state, reference))
              for state in protocol.PRIMARY_STATES]
    primary = deltas[0]
    repeat = _loss(_row(indexed, protocol.EXACT_REPEAT, candidate)) - _loss(
        _row(indexed, protocol.EXACT_REPEAT, reference)
    )
    spreads = {
        arm: abs(_loss(_row(indexed, protocol.EXACT_REPEAT, arm))
                 - _loss(_row(indexed, protocol.PRIMARY_STATES[0], arm)))
        for arm in (reference, candidate)
    }
    mean = statistics.fmean(deltas)
    passed = all(delta < 0 for delta in deltas) and mean <= threshold and primary < 0 and repeat < 0
    return {"candidate": candidate, "reference": reference, "primary_deltas": deltas,
            "primary_mean_delta": mean, "primary_worst_harm": max(deltas),
            "repeat": {"primary_delta": primary, "repeat_delta": repeat,
                       "delta_spread": abs(repeat - primary), "arm_loss_spreads": spreads,
                       "direction_consistent": primary < 0 and repeat < 0}, "passed": passed}


def summarize_stage_a(rows: list[dict]) -> dict[str, object]:
    indexed = _index(rows, set(protocol.ordered_stage_a_tasks()))
    naadam = _effect(indexed, protocol.NAADAM, protocol.CONTROL,
                      protocol.SELECTED_MAX_MEAN_DELTA)
    reset = _effect(indexed, protocol.RESET_NAADAM, protocol.NAADAM,
                    protocol.RESET_MAX_MEAN_DELTA)
    selected = protocol.RESET_NAADAM if reset["passed"] else protocol.NAADAM
    selected_gate = _effect(indexed, selected, protocol.CONTROL,
                            protocol.SELECTED_MAX_MEAN_DELTA)
    passed = bool(selected_gate["passed"])
    return {"schema_version": 1, "experiment": protocol.EXPERIMENT, "stage": "A",
            "public_naadam_vs_control": naadam, "reset_increment": reset,
            "selected_arm": selected if passed else None, "selected_vs_control": selected_gate,
            "decision": "run_stage_b" if passed else "stop_naadam_family",
            "stage_b_authorized": passed, "four_hour_launch_authorized": False,
            "submission_promotion_authorized": False, "codabench_mutation_authorized": False}


def summarize_stage_b(stage_a_rows: list[dict], population_rows: list[dict], selected: str) -> dict:
    stage_a = summarize_stage_a(stage_a_rows)
    if not stage_a["stage_b_authorized"] or stage_a["selected_arm"] != selected:
        raise ValueError("Stage B family was not selected by the frozen Stage A gate")
    tasks = protocol.ordered_stage_b_tasks(selected)
    indexed = _index(population_rows, set(tasks))
    stage_a_index = _index(stage_a_rows, set(protocol.ordered_stage_a_tasks()))
    primary = _row(stage_a_index, protocol.STAGE_B_STATE, selected)
    repeated = _row(stage_a_index, protocol.EXACT_REPEAT, selected)
    reference = max(primary["recorded_eval_count"], repeated["recorded_eval_count"])
    profiles, eligible = {}, []
    for task in tasks:
        population, row = task[4], indexed[task]
        evaluations, seconds = row["recorded_eval_count"], float(row["scored_seconds"])
        feasible = float(row["feasible_fraction"])
        if not math.isfinite(seconds) or seconds <= 0 or not math.isfinite(feasible) or not 0 <= feasible <= 1:
            raise ValueError("Stage-B runtime or feasibility summary is invalid")
        ratio = evaluations / reference
        qualifies = ratio >= protocol.MIN_THROUGHPUT_RATIO
        if qualifies:
            eligible.append(population)
        profiles[str(population)] = {"eval_count": evaluations, "internal_eval_count": row["eval_count"],
            "evaluations_per_scored_second": evaluations / seconds, "throughput_ratio": ratio,
            "generations": evaluations // population, "evaluations_per_chain": evaluations / population,
            "feasible_fraction": feasible, "retained_finite_feasible": row["retained_finite_feasible"],
            "best_feasible_loss": _loss(row), "loss_delta_vs_primary_p1": _loss(row) - _loss(primary),
            "loss_is_descriptive_only": True, "future_candidate_eligible": qualifies}
    population = min(eligible) if eligible else None
    decision = f"nominate_p{population}_for_exp077" if population else "stop_population_scaling"
    return {"schema_version": 1, "experiment": protocol.EXPERIMENT, "stage": "B",
            "selected_arm": selected, "p1_reference_eval_count": reference, "profiles": profiles,
            "selected_population": population, "decision": decision, "loss_promotion_authorized": False,
            "four_hour_launch_authorized": False, "submission_promotion_authorized": False,
            "p16_p32_authorized": False}

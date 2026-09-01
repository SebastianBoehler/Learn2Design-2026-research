from __future__ import annotations

from pathlib import Path

import pytest

from lab.experiments.exp076 import protocol
from lab.experiments.exp076.gate import summarize_stage_a, summarize_stage_b

ROOT = Path(__file__).resolve().parents[2]


def _stage_a_row(task: tuple[int, int, int, str, int], loss: float, eval_count: int = 1_000) -> dict:
    topology, optimizer, replicate, arm, population = task
    return {
        "topology_seed": topology,
        "optimizer_seed": optimizer,
        "replicate": replicate,
        "arm": arm,
        "population_size": population,
        "best_feasible_loss": loss,
        "eval_count": eval_count,
        "recorded_eval_count": eval_count,
        "scored_seconds": protocol.BUDGET_SECONDS,
        "feasible_fraction": 0.5,
        "retained_finite_feasible": True,
    }


def _passing_stage_a_rows() -> list[dict]:
    losses = {
        (328, 0, protocol.CONTROL): 4.0,
        (328, 0, protocol.NAADAM): 3.5,
        (328, 0, protocol.RESET_NAADAM): 3.1,
        (329, 0, protocol.CONTROL): 4.0,
        (329, 0, protocol.NAADAM): 3.6,
        (329, 0, protocol.RESET_NAADAM): 3.2,
        (328, 1, protocol.CONTROL): 4.1,
        (328, 1, protocol.NAADAM): 3.6,
        (328, 1, protocol.RESET_NAADAM): 3.2,
    }
    return [_stage_a_row(task, losses[(task[0], task[2], task[3])]) for task in protocol.ordered_stage_a_tasks()]


def test_stage_a_is_the_frozen_nine_task_latin_square() -> None:
    tasks = protocol.ordered_stage_a_tasks()

    assert protocol.BUDGET_SECONDS == 270
    assert protocol.CHECKPOINT_FRACTIONS == (0.10, 0.20, 0.25, 0.50, 0.60, 0.75, 1.0)
    assert protocol.TRACE_EVALUATIONS == (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1_024)
    assert len(tasks) == 9
    grouped = [tasks[index : index + 3] for index in range(0, 9, 3)]
    assert [[task[3] for task in group] for group in grouped] == [
        [protocol.CONTROL, protocol.NAADAM, protocol.RESET_NAADAM],
        [protocol.RESET_NAADAM, protocol.CONTROL, protocol.NAADAM],
        [protocol.NAADAM, protocol.RESET_NAADAM, protocol.CONTROL],
    ]
    assert [(group[0][0], group[0][1], group[0][2]) for group in grouped] == [
        (328, 76_101, 0),
        (329, 76_102, 0),
        (328, 76_101, 1),
    ]
    assert all(task[4] == 1 for task in tasks)


def test_stage_b_is_the_conditional_p2_p4_p8_profile_on_the_repeated_state() -> None:
    tasks = protocol.ordered_stage_b_tasks(protocol.RESET_NAADAM)

    assert tasks == (
        (328, 76_101, 0, protocol.RESET_NAADAM, 2),
        (328, 76_101, 0, protocol.RESET_NAADAM, 4),
        (328, 76_101, 0, protocol.RESET_NAADAM, 8),
    )
    assert len({protocol.task_id(*task) for task in tasks}) == 3
    with pytest.raises(ValueError, match="selected NAAdam family"):
        protocol.ordered_stage_b_tasks(protocol.CONTROL)


def test_task_ids_reject_every_coordinate_outside_the_frozen_adaptive_matrix() -> None:
    ids = {protocol.task_id(*task) for task in protocol.ordered_stage_a_tasks()}
    ids.update(protocol.task_id(*task) for task in protocol.ordered_stage_b_tasks(protocol.NAADAM))
    ids.update(protocol.task_id(*task) for task in protocol.ordered_stage_b_tasks(protocol.RESET_NAADAM))

    assert len(ids) == 15
    with pytest.raises(ValueError, match="frozen EXP-076 matrix"):
        protocol.task_id(328, 76_101, 0, protocol.CONTROL, 2)
    with pytest.raises(ValueError, match="frozen EXP-076 matrix"):
        protocol.task_id(328, 76_101, 0, protocol.NAADAM, 16)


def test_stage_a_selects_reset_only_after_increment_and_control_gates_pass() -> None:
    result = summarize_stage_a(_passing_stage_a_rows())

    assert result["reset_increment"]["passed"] is True
    assert result["selected_arm"] == protocol.RESET_NAADAM
    assert result["selected_vs_control"]["passed"] is True
    assert result["decision"] == "run_stage_b"
    assert result["stage_b_authorized"] is True
    assert result["four_hour_launch_authorized"] is False
    assert result["submission_promotion_authorized"] is False


def test_stage_a_falls_back_to_plain_naadam_when_reset_increment_fails() -> None:
    rows = _passing_stage_a_rows()
    reset_second = next(row for row in rows if row["topology_seed"] == 329 and row["arm"] == protocol.RESET_NAADAM)
    reset_second["best_feasible_loss"] = 4.0

    result = summarize_stage_a(rows)

    assert result["reset_increment"]["passed"] is False
    assert result["selected_arm"] == protocol.NAADAM
    assert result["decision"] == "run_stage_b"


def test_stage_a_stops_on_a_selected_family_repeat_sign_reversal() -> None:
    rows = _passing_stage_a_rows()
    next(row for row in rows if row["topology_seed"] == 329 and row["arm"] == protocol.RESET_NAADAM)[
        "best_feasible_loss"
    ] = 4.0
    next(row for row in rows if row["replicate"] == 1 and row["arm"] == protocol.NAADAM)["best_feasible_loss"] = 4.5

    result = summarize_stage_a(rows)

    assert result["selected_arm"] is None
    assert result["selected_vs_control"]["repeat"]["direction_consistent"] is False
    assert result["decision"] == "stop_naadam_family"
    assert result["stage_b_authorized"] is False


def test_stage_a_records_large_repeat_spread_without_adding_a_posthoc_cutoff() -> None:
    rows = _passing_stage_a_rows()
    for row in rows:
        if row["replicate"] == 1:
            row["best_feasible_loss"] += 10.0

    result = summarize_stage_a(rows)

    repeat = result["selected_vs_control"]["repeat"]
    assert max(repeat["arm_loss_spreads"].values()) > 9.0
    assert repeat["direction_consistent"] is True
    assert result["decision"] == "run_stage_b"


def test_stage_b_uses_the_larger_repeat_p1_count_and_smallest_qualified_population() -> None:
    stage_a = _passing_stage_a_rows()
    for row in stage_a:
        if row["topology_seed"] == 328 and row["arm"] == protocol.RESET_NAADAM:
            count = 1_100 if row["replicate"] == 1 else 1_000
            row["eval_count"] = count
            row["recorded_eval_count"] = count
    population_rows = [
        _stage_a_row(task, loss=8.0, eval_count=eval_count)
        for task, eval_count in zip(
            protocol.ordered_stage_b_tasks(protocol.RESET_NAADAM),
            (2_000, 2_200, 2_300),
            strict=True,
        )
    ]

    result = summarize_stage_b(stage_a, population_rows, protocol.RESET_NAADAM)

    assert result["p1_reference_eval_count"] == 1_100
    assert result["profiles"]["2"]["throughput_ratio"] == pytest.approx(2_000 / 1_100)
    assert result["profiles"]["2"]["evaluations_per_scored_second"] == pytest.approx(2_000 / protocol.BUDGET_SECONDS)
    assert result["profiles"]["2"]["feasible_fraction"] == 0.5
    assert result["profiles"]["2"]["retained_finite_feasible"] is True
    assert result["profiles"]["2"]["loss_is_descriptive_only"] is True
    assert result["selected_population"] == 2
    assert result["decision"] == "nominate_p2_for_exp077"
    assert result["submission_promotion_authorized"] is False
    assert result["p16_p32_authorized"] is False


def test_stage_b_stops_when_no_population_reaches_the_throughput_floor() -> None:
    stage_a = _passing_stage_a_rows()
    population_rows = [
        _stage_a_row(task, loss=2.0, eval_count=eval_count)
        for task, eval_count in zip(
            protocol.ordered_stage_b_tasks(protocol.RESET_NAADAM),
            (1_500, 1_600, 1_700),
            strict=True,
        )
    ]

    result = summarize_stage_b(stage_a, population_rows, protocol.RESET_NAADAM)

    assert result["selected_population"] is None
    assert result["decision"] == "stop_population_scaling"


def test_stage_a_rejects_an_incomplete_or_nonfeasible_matrix() -> None:
    with pytest.raises(ValueError, match="incomplete or unexpected"):
        summarize_stage_a(_passing_stage_a_rows()[:-1])

    rows = _passing_stage_a_rows()
    rows[0]["retained_finite_feasible"] = False
    with pytest.raises(ValueError, match="finite feasible"):
        summarize_stage_a(rows)


def test_preregistration_freezes_the_refined_budget_and_claim_boundary() -> None:
    text = (ROOT / "lab/experiments/exp076/preregistration.md").read_text(encoding="utf-8")

    assert "270 scored seconds" in text
    assert "source-pinned public-recipe" in text
    assert "does not reproduce" in text
    assert "5,700 seconds" in text
    assert "$5.50" in text
    assert "loss is descriptive only" in text
    assert "p16 or p32" in text
    assert "10%, 20%, 25%, 50%, 60%, 75%, and 100%" in text
    assert "1, 2, 4, 8, 16, 32, 64, 128, 256, 512, and 1024" in text

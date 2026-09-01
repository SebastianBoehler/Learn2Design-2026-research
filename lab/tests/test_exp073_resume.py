from __future__ import annotations

import json

import pytest

from lab.experiments.exp072 import protocol as exp072_protocol
from lab.experiments.exp073 import continuation, resume_runner


SOURCE = "301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70"


def _row() -> dict:
    return {
        "experiment": exp072_protocol.EXPERIMENT,
        "stage": "B",
        "topology_seed": 319,
        "optimizer_seed": exp072_protocol.OPTIMIZER_SEED,
        "arm": exp072_protocol.PARALLEL,
        "budget_seconds": 1200,
        "campaign_source_fingerprint": SOURCE,
        "status": "success",
        "strict_clock_ok": True,
        "preclock_eval_count": 0,
        "retained_finite_feasible": True,
        "best_feasible_loss": 1.25,
    }


def test_resume_process_hard_exits_only_after_a_valid_durable_row_is_flushed() -> None:
    events = []

    def run_task(**kwargs):
        events.append(("run", kwargs))
        return _row()

    def write_line(value: str):
        events.append(("write", json.loads(value)))

    resume_runner.run_main(
        topology_seed=319,
        optimizer_seed=exp072_protocol.OPTIMIZER_SEED,
        seconds=1200,
        arm=exp072_protocol.PARALLEL,
        run_task=run_task,
        write_line=write_line,
        hard_exit=lambda code: events.append(("exit", code)),
    )

    assert [event[0] for event in events] == ["run", "write", "exit"]
    assert events[-1] == ("exit", 0)


def test_resume_process_refuses_hard_exit_when_the_durable_row_is_invalid() -> None:
    exits = []
    invalid = _row() | {"campaign_source_fingerprint": "f" * 64}
    with pytest.raises(RuntimeError, match="source fingerprint"):
        resume_runner.run_main(
            topology_seed=319,
            optimizer_seed=exp072_protocol.OPTIMIZER_SEED,
            seconds=1200,
            arm=exp072_protocol.PARALLEL,
            run_task=lambda **kwargs: invalid,
            write_line=lambda value: None,
            hard_exit=exits.append,
        )
    assert exits == []


def test_continuation_runs_only_missing_stage_b_tasks_and_never_repeats_control_319() -> None:
    completed = {(319, exp072_protocol.CONTROL)}
    tasks = continuation.stage_b_tasks(completed, exp072_protocol.PARALLEL)
    assert tasks[0] == (319, exp072_protocol.PARALLEL)
    assert (319, exp072_protocol.CONTROL) not in tasks
    assert len(tasks) == 7
    assert tasks[-2:] == [
        (322, exp072_protocol.PARALLEL),
        (322, exp072_protocol.CONTROL),
    ]


def test_continuation_accepts_only_the_frozen_stage_a_selection() -> None:
    summary = {
        "stage": "A",
        "decision": "run_stage_b",
        "selected_candidate": exp072_protocol.PARALLEL,
        "submission_promotion_authorized": False,
    }
    assert continuation.selected_candidate(summary) == exp072_protocol.PARALLEL
    with pytest.raises(ValueError, match="frozen Stage A"):
        continuation.selected_candidate(summary | {"selected_candidate": exp072_protocol.PARALLEL_RESTART})

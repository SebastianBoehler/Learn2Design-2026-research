from __future__ import annotations

import importlib
import sys
from pathlib import Path
from unittest.mock import patch

import jax.numpy as jnp
import numpy as np
import pytest


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def module(name: str):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError:
        pytest.fail(f"EXP-051 module is not implemented: {name}")


def test_frozen_matrix_is_ten_fresh_counterbalanced_pairs() -> None:
    protocol = module("protocol")

    assert protocol.TOPOLOGY_SEEDS == tuple(range(137, 147))
    assert protocol.SECONDS == 1200
    assert protocol.ARMS == (protocol.CONTROL, protocol.CANDIDATE)
    assert all(
        protocol.ARM_ORDER[seed]
        == ((protocol.CONTROL, protocol.CANDIDATE) if index % 2 == 0 else (protocol.CANDIDATE, protocol.CONTROL))
        for index, seed in enumerate(protocol.TOPOLOGY_SEEDS)
    )


def test_gate_uses_mean_and_bootstrap_not_win_count_as_primary() -> None:
    gate = module("gate")
    deltas = [-1.0] * 5 + [0.1] * 5

    result = gate.evaluate_deltas(deltas)

    assert result["candidate_win_count"] == 5
    assert result["paired_mean_delta"] < 0.0
    assert result["paired_bootstrap_upper_95"] < 0.0
    assert result["primary_pass"] is True


def test_prefix_analysis_reports_sign_agreement_without_early_stopping() -> None:
    analysis = module("prefix_analysis")
    pairs = [
        {"final_delta": -1.0, "prefix_deltas": {"0.10": 0.2, "0.25": -0.2, "0.50": -0.8, "0.75": -0.9}},
        {"final_delta": 1.0, "prefix_deltas": {"0.10": -0.2, "0.25": 0.2, "0.50": 0.8, "0.75": 0.9}},
    ]

    report = analysis.summarize_prefix_transfer(pairs)

    assert report["0.10"]["sign_agreement"] == 0.0
    assert report["0.50"]["sign_agreement"] == 1.0
    assert report["policy"] == "diagnostic_only_no_early_stop"


def test_wandb_payload_is_post_score_and_contains_identity() -> None:
    publish = module("wandb_publish")
    row = {
        "experiment": "EXP-051-submission-vs-adam",
        "topology_seed": 137,
        "optimizer_seed": 51101,
        "arm": "submission-archive20-archive60-adam-0.2",
        "budget_seconds": 1200,
        "best_feasible_loss": 1.25,
        "scored_seconds": 1200.1,
        "eval_count": 3000,
        "feasible_fraction": 0.7,
        "feasible_loss_curve": {"0.10": 4.0, "0.25": 3.0, "0.50": 2.0, "0.75": 1.5, "1.00": 1.25},
    }

    payload = publish.build_payload(row)

    assert payload["config"]["topology_seed"] == 137
    assert payload["summary"]["best_feasible_loss"] == 1.25
    assert payload["summary"]["publication_phase"] == "post_score"
    assert payload["history"][-1]["best_feasible_loss"] == 1.25


class TimedObjective:
    def __init__(self) -> None:
        self.max_time = 3.0
        self.time_elapsed = 0.0
        self.events: list[str] = []
        self.evaluated_params: list[np.ndarray] = []

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def warmup_value_and_grad_aux(self) -> None:
        self.events.append("warmup")

    def start_logging(self) -> None:
        self.events.append("start_logging")

    def random_params_unbounded(self, *, rng_key):
        del rng_key
        self.events.append("random_params")
        return jnp.asarray([1.0, -1.0])

    def value_and_grad_aux(self, params):
        self.events.append("evaluate")
        self.evaluated_params.append(np.asarray(params).copy())
        self.time_elapsed += 1.0
        return jnp.asarray(1.0), jnp.asarray([1.0, -1.0]), {"is_feasible": jnp.asarray(True)}


def test_plain_adam_has_no_reset_and_starts_target_work_after_clock() -> None:
    optimizer = module("optimizer")
    protocol = module("protocol")
    objective = TimedObjective()
    algorithm = optimizer.make_algorithm(protocol.CONTROL)

    with patch.object(algorithm, "prepare", return_value=(7, None)):
        algorithm.optimize(objective, random_seed=7)

    assert objective.events.index("start_logging") < objective.events.index("random_params")
    assert algorithm.reset_events == []
    assert len(objective.evaluated_params) == 3


def test_candidate_is_exact_submission_algorithm() -> None:
    optimizer = module("optimizer")
    protocol = module("protocol")

    algorithm = optimizer.make_algorithm(protocol.CANDIDATE)

    assert algorithm.algorithm_str == "adam_lr02_archive20_archive60"


def test_runner_rejects_tasks_outside_frozen_matrix() -> None:
    runner = module("runner")
    protocol = module("protocol")

    with pytest.raises(ValueError, match="frozen task matrix"):
        runner.validate_task_identity(
            topology_seed=999,
            optimizer_seed=protocol.OPTIMIZER_SEED,
            arm=protocol.CONTROL,
            seconds=protocol.SECONDS,
        )


def test_curve_records_requested_prefixes() -> None:
    runner = module("runner")
    losses = [np.asarray([4.0]), np.asarray([2.0]), np.asarray([1.0])]
    feasible = [np.asarray([True]), np.asarray([True]), np.asarray([True])]
    times = [np.asarray([100.0]), np.asarray([600.0]), np.asarray([1200.0])]

    curve = runner.feasible_loss_curve(losses, feasible, times, 1200)

    assert curve == {"0.10": 4.0, "0.25": 4.0, "0.50": 2.0, "0.75": 2.0, "1.00": 1.0}


def test_report_uses_candidate_minus_control_deltas() -> None:
    summarize = module("summarize")
    protocol = module("protocol")
    control = {
        seed: {"best_feasible_loss": 2.0, "feasible_loss_curve": {key: 2.0 for key in ("0.10", "0.25", "0.50", "0.75", "1.00")}}
        for seed in protocol.TOPOLOGY_SEEDS
    }
    candidate = {
        seed: {"best_feasible_loss": 1.0, "feasible_loss_curve": {key: 1.0 for key in ("0.10", "0.25", "0.50", "0.75", "1.00")}}
        for seed in protocol.TOPOLOGY_SEEDS
    }

    report = summarize.build_report(control, candidate, "a" * 64)

    assert report["gate"]["paired_mean_delta"] == -1.0
    assert report["gate"]["primary_pass"] is True
    assert report["prefix_transfer"]["0.50"]["sign_agreement"] == 1.0


def test_campaign_bounds_wandb_and_imports_only_the_existing_pod_secret() -> None:
    script = (HERE / "run_campaign.sh").read_text(encoding="utf-8")

    assert "/proc/1/environ" in script
    assert "timeout 60s" in script
    assert "EXP051_WANDB_ERROR" in script
    assert "wandb_available=false" in script

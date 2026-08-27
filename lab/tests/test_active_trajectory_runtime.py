from __future__ import annotations

from pathlib import Path

import jax.numpy as jnp
import numpy as np
import pytest

from lab.active_trajectory.checkpoint import RuntimeCheckpoint, load_checkpoint, save_checkpoint
from lab.active_trajectory.protocol import (
    ARCHIVE_RESET,
    CONTINUE,
    RESET_CURRENT,
    ROLE_PRIOR_RESCUE,
    ActionToken,
    Trajectory,
)
from lab.active_trajectory.runtime import (
    apply_action,
    make_transform,
    run_action_window,
    run_archive_refinement,
    run_prefix,
)


class FakeObjective:
    def __init__(
        self, max_time: int = 8, feasible_after: int = 0, step_seconds: float = 1.0
    ) -> None:
        self.max_time = max_time
        self.feasible_after = feasible_after
        self.step_seconds = step_seconds
        self.time_elapsed = 0.0
        self.eval_count = 0
        self.loss_history: list[float] = []
        self.is_feasible_history: list[bool] = []

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def value_and_grad(self, params):
        loss = jnp.sum(jnp.square(params))
        grad = 2.0 * params
        self.time_elapsed += self.step_seconds
        self.eval_count += 1
        self.loss_history.append(float(loss))
        self.is_feasible_history.append(self.eval_count > self.feasible_after)
        return loss, grad


def _fork() -> RuntimeCheckpoint:
    params = jnp.asarray([2.0, -1.0])
    transform = make_transform()
    return RuntimeCheckpoint(
        params=params,
        optimizer_state=transform.init(params),
        last_grad=jnp.asarray([4.0, -2.0]),
        last_update=jnp.asarray([-0.2, 0.2]),
        archive_params=jnp.asarray([0.5, -0.5]),
        archive_loss=0.5,
        eval_count=5,
        base_hash="b" * 64,
        campaign_source_fingerprint="a" * 64,
        topology_seed=178,
        optimizer_seed=69101,
        prefix_seconds=120,
        features={"clock_fraction": 0.2},
    )


def test_checkpoint_round_trip_and_tamper_rejection(tmp_path: Path) -> None:
    manifest = save_checkpoint(tmp_path, _fork())
    loaded = load_checkpoint(tmp_path, make_transform().init(_fork().params))
    assert loaded.fingerprint == manifest["state_fingerprint"]
    np.testing.assert_array_equal(loaded.archive_params, _fork().archive_params)
    (tmp_path / "params.npy").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="checkpoint mismatch"):
        load_checkpoint(tmp_path, make_transform().init(_fork().params))


def test_action_semantics_preserve_or_reset_expected_state() -> None:
    fork = _fork()
    continued = apply_action(fork, CONTINUE)
    current_reset = apply_action(fork, RESET_CURRENT)
    archive_reset = apply_action(fork, ARCHIVE_RESET)
    rescue = apply_action(fork, ROLE_PRIOR_RESCUE, rescue_params=jnp.asarray([0.2, 0.1]))
    np.testing.assert_array_equal(continued.params, fork.params)
    assert continued.optimizer_state is fork.optimizer_state
    np.testing.assert_array_equal(current_reset.params, fork.params)
    assert current_reset.optimizer_state is not fork.optimizer_state
    np.testing.assert_array_equal(archive_reset.params, fork.archive_params)
    np.testing.assert_array_equal(rescue.params, jnp.asarray([0.2, 0.1]))


def test_invalid_trajectory_fails_closed_without_losing_archive() -> None:
    objective = FakeObjective()
    result = run_action_window(
        objective,
        _fork(),
        trajectory=None,
        micro_window_seconds=1,
        total_scored_seconds=20,
    )
    assert result.fallback_reason == "invalid trajectory proposal"
    assert result.checkpoint.archive_loss == _fork().archive_loss
    assert result.exploration_fraction == 0.0


def test_model_overhead_limit_fails_closed() -> None:
    result = run_action_window(
        FakeObjective(),
        _fork(),
        trajectory=Trajectory((ActionToken(CONTINUE, 1),)),
        micro_window_seconds=1,
        total_scored_seconds=20,
        model_seconds=1.0,
    )
    assert result.fallback_reason == "model overhead limit"
    assert result.checkpoint.archive_loss == _fork().archive_loss


def test_prefix_builds_finite_causal_checkpoint() -> None:
    objective = FakeObjective(max_time=8)
    params = jnp.asarray([2.0, -1.0])
    checkpoint, trace = run_prefix(
        objective,
        params,
        source="a" * 64,
        topology_seed=178,
        optimizer_seed=69101,
        base_hash="b" * 64,
        total_scored_seconds=40,
    )
    assert checkpoint.archive_loss < float("inf")
    assert checkpoint.features["clock_fraction"] == pytest.approx(0.2)
    assert checkpoint.eval_count == objective.eval_count
    assert trace


def test_prefix_features_ignore_infinite_pre_feasibility_archive_placeholders() -> None:
    objective = FakeObjective(max_time=8, feasible_after=2)
    checkpoint, _ = run_prefix(
        objective,
        jnp.asarray([2.0, -1.0]),
        source="a" * 64,
        topology_seed=178,
        optimizer_seed=69101,
        base_hash="b" * 64,
        total_scored_seconds=40,
    )
    assert np.isfinite(checkpoint.features["short_improvement"])
    assert np.isfinite(checkpoint.features["long_improvement"])


def test_action_window_is_bounded_and_refinement_reanchors_archive() -> None:
    objective = FakeObjective(max_time=8)
    trajectory = Trajectory((ActionToken(CONTINUE, 2), ActionToken(RESET_CURRENT, 2)))
    result = run_action_window(
        objective,
        _fork(),
        trajectory=trajectory,
        micro_window_seconds=1,
        total_scored_seconds=10,
    )
    assert result.fallback_reason is None
    assert result.exploration_fraction <= 0.4
    assert [row["action"] for row in result.decisions] == [CONTINUE, RESET_CURRENT]
    assert all("after_features" in row for row in result.decisions)
    refined = run_archive_refinement(objective, result.checkpoint)
    assert objective.budget_exceeded
    assert refined.archive_loss <= _fork().archive_loss


def test_action_window_records_atomic_evaluation_crossing_the_forty_percent_target() -> None:
    objective = FakeObjective(max_time=8, step_seconds=1.1)
    result = run_action_window(
        objective,
        _fork(),
        trajectory=Trajectory((ActionToken(CONTINUE, 4),)),
        micro_window_seconds=1,
        total_scored_seconds=10,
    )
    assert result.exploration_fraction == pytest.approx(0.44)
    assert result.exploration_boundary == {
        "target_seconds": pytest.approx(4.0),
        "actual_seconds": pytest.approx(4.4),
        "overshoot_seconds": pytest.approx(0.4),
        "evaluation_started_seconds": pytest.approx(3.3),
        "evaluation_finished_seconds": pytest.approx(4.4),
    }

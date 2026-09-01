from __future__ import annotations

import hashlib
import inspect
from pathlib import Path

import jax.numpy as jnp
import numpy as np
import pytest

from lab.experiments.exp076.optimizer import make_algorithm

ROOT = Path(__file__).resolve().parents[2]


def _loaded_source_sha256(algorithm: object) -> str:
    source = inspect.getsourcefile(type(algorithm))
    assert source is not None
    return hashlib.sha256(Path(source).read_bytes()).hexdigest()


def test_factory_loads_the_byte_pinned_public_controls() -> None:
    submission = make_algorithm("submission48")
    official = make_algorithm("official-naadam")

    assert type(submission).__name__ == "MyAlgorithm"
    assert _loaded_source_sha256(submission) == ("97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8")
    assert type(official).__name__ == "NAAdamGD"
    assert _loaded_source_sha256(official) == ("4e999e7a27cec91ff8df0fd18b3ad61dbe17ca4a95ed7dcdadae5013ce032599")


def test_factory_rejects_unregistered_population_tasks() -> None:
    for population_size in (3, 16, 32):
        with pytest.raises(ValueError, match="population size"):
            make_algorithm("official-naadam", population_size=population_size)
    with pytest.raises(ValueError, match="selected NAAdam family"):
        make_algorithm("submission48", population_size=2)

    population = make_algorithm("official-naadam", population_size=2)
    with pytest.raises(ValueError, match="explicit matched fork"):
        population.optimize(object(), init_params=None)


class _SingleObjective:
    max_time = 50.0

    def __init__(self) -> None:
        self.eval_count = 0
        self.time_elapsed = 0.0
        self.started = False
        self.loss_history: list[float] = []
        self.is_feasible_history: list[bool] = []
        self.params_history: list[np.ndarray] = []
        self.time_steps: list[float] = []
        self._losses = (5.0, 6.0, 4.0, 7.0, 3.0)
        self._feasible = (True, False, True, True, True)

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    @property
    def budget_progress_fraction(self) -> float:
        return self.time_elapsed / self.max_time

    @property
    def evals_since_improvement(self) -> int:
        return 0

    def set_space_mode(self, unbounded: bool) -> None:
        assert unbounded and not self.started

    def set_seed(self, seed: int) -> None:
        self.seed = seed

    def warmup_value_and_grad(self) -> None:
        assert not self.started

    def start_logging(self) -> None:
        self.started = True

    def value_and_grad(self, params):
        assert self.started
        index = self.eval_count
        value = self._losses[index]
        self.params_history.append(np.asarray(params).copy())
        self.loss_history.append(value)
        self.is_feasible_history.append(self._feasible[index])
        self.eval_count += 1
        self.time_elapsed += 10.0
        self.time_steps.append(self.time_elapsed)
        return value, jnp.asarray([1.0, -0.5])


def test_reset_naadam_reanchors_only_to_prior_feasible_points() -> None:
    objective = _SingleObjective()
    algorithm = make_algorithm("reset-naadam")

    algorithm.optimize(
        objective,
        init_params=np.asarray([2.0, -2.0]),
        random_seed=7,
        noise_std_start=0.0,
        noise_std_end=0.0,
    )

    diagnostics = algorithm.diagnostics
    assert diagnostics["preclock_eval_count"] == 0
    assert diagnostics["population_size"] == 1
    assert diagnostics["reset_thresholds"] == [0.2, 0.6]
    assert [event["eval_count_before_reset"] for event in diagnostics["reset_events"]] == [1, 3]
    assert all(event["reanchored_chain_count"] == 1 for event in diagnostics["reset_events"])
    assert diagnostics["noise_schedule_reset"] is False
    assert diagnostics["reset_rng_draws"] == 0
    np.testing.assert_array_equal(objective.params_history[1], objective.params_history[0])
    np.testing.assert_array_equal(objective.params_history[3], objective.params_history[2])


class _QuadraticObjective:
    max_time = 30.0

    def __init__(self) -> None:
        self.eval_count = 0
        self.time_elapsed = 0.0
        self.started = False
        self.loss_history: list[object] = []
        self.is_feasible_history: list[object] = []
        self.params_history: list[np.ndarray] = []

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    @property
    def budget_progress_fraction(self) -> float:
        return self.time_elapsed / self.max_time

    @property
    def evals_since_improvement(self) -> int:
        return 0

    def set_space_mode(self, unbounded: bool) -> None:
        assert unbounded and not self.started

    def set_seed(self, seed: int) -> None:
        self.seed = seed

    def warmup_value_and_grad(self) -> None:
        assert not self.started

    def warmup_vmap_value_and_grad(self, batch_size: int) -> None:
        self.batch_size = batch_size
        assert not self.started

    def start_logging(self) -> None:
        self.started = True

    def value_and_grad(self, params):
        values = jnp.asarray(params)
        self.params_history.append(np.asarray(values).copy())
        loss = jnp.sum(jnp.square(values))
        self.loss_history.append(loss)
        self.is_feasible_history.append(True)
        self.eval_count += 1
        self.time_elapsed += 10.0
        return loss, 2.0 * values

    def vmap_value_and_grad(self, params):
        values = jnp.asarray(params)
        self.params_history.append(np.asarray(values).copy())
        losses = jnp.sum(jnp.square(values), axis=1)
        self.loss_history.append(losses)
        self.is_feasible_history.append(np.ones(values.shape[0], dtype=bool))
        self.eval_count += int(values.shape[0])
        self.time_elapsed += 10.0
        return losses, 2.0 * values


@pytest.mark.parametrize("arm", ["official-naadam", "reset-naadam"])
def test_population_preserves_the_selected_p1_chain_and_adds_only_noise_paths(arm: str) -> None:
    initial = np.asarray([0.25, -0.5, 0.75])
    scalar_objective = _QuadraticObjective()
    scalar = make_algorithm(arm)
    scalar.optimize(
        scalar_objective,
        init_params=initial,
        random_seed=76_101,
        noise_anneal_budget_fraction=0.5,
    )

    population_objective = _QuadraticObjective()
    population = make_algorithm(arm, population_size=4)
    population.optimize(
        population_objective,
        init_params=initial,
        random_seed=76_101,
        noise_anneal_budget_fraction=0.5,
    )

    scalar_trace = np.asarray(scalar_objective.params_history)
    population_trace = np.asarray(population_objective.params_history)
    np.testing.assert_allclose(population_trace[:, 0], scalar_trace, rtol=0, atol=0)
    key_hashes = population.diagnostics["initial_noise_key_sha256_by_chain"]
    assert len(set(key_hashes)) == 4
    assert population.diagnostics["population_size"] == 4
    assert population.diagnostics["generation_count"] == 3
    assert population.diagnostics["evaluations_per_chain"] == 3
    assert population_objective.eval_count == 12


class _PopulationArchiveObjective(_QuadraticObjective):
    def vmap_value_and_grad(self, params):
        values = jnp.asarray(params)
        generation = len(self.loss_history)
        losses = jnp.asarray(((5.0, 1.0), (4.0, 3.0), (2.0, 2.0))[generation])
        feasible = np.asarray(((True, False), (True, True), (True, True))[generation])
        self.params_history.append(np.asarray(values).copy())
        self.loss_history.append(losses)
        self.is_feasible_history.append(feasible)
        self.eval_count += 2
        self.time_elapsed += 10.0
        return losses, jnp.ones_like(values)


class _StrictClockCrossingObjective(_QuadraticObjective):
    max_time = 25.0

    def value_and_grad(self, params):
        if self.time_elapsed + 10.0 > self.max_time:
            self.time_elapsed += 10.0
            return 0.0, jnp.ones_like(params)
        return super().value_and_grad(params)

    def vmap_value_and_grad(self, params):
        if self.time_elapsed + 10.0 > self.max_time:
            self.time_elapsed += 10.0
            return jnp.zeros(params.shape[0]), jnp.ones_like(params)
        return super().vmap_value_and_grad(params)


def test_population_reset_reanchors_each_chain_only_to_its_feasible_archive() -> None:
    objective = _PopulationArchiveObjective()
    algorithm = make_algorithm("reset-naadam", population_size=2)

    algorithm.optimize(
        objective,
        init_params=np.asarray([2.0, -2.0]),
        random_seed=7,
        noise_std_start=0.0,
        noise_std_end=0.0,
    )

    first, second = algorithm.diagnostics["reset_events"]
    assert first["reanchored_chain_count"] == 1
    assert second["reanchored_chain_count"] == 2
    assert first["archive_params_sha256_by_chain"][0] is not None
    assert first["archive_params_sha256_by_chain"][1] is None
    assert all(value is not None for value in second["archive_params_sha256_by_chain"])
    np.testing.assert_array_equal(objective.params_history[1][0], objective.params_history[0][0])
    assert not np.array_equal(objective.params_history[1][1], objective.params_history[0][1])
    np.testing.assert_array_equal(objective.params_history[2], objective.params_history[1])


def test_diagnostics_count_only_strict_clock_admitted_generations() -> None:
    initial = np.asarray([0.25, -0.5, 0.75])
    scalar_objective = _StrictClockCrossingObjective()
    scalar = make_algorithm("reset-naadam")
    scalar.optimize(
        scalar_objective,
        init_params=initial,
        random_seed=76_101,
        noise_std_start=0.0,
        noise_std_end=0.0,
    )

    population_objective = _StrictClockCrossingObjective()
    population = make_algorithm("official-naadam", population_size=2)
    population.optimize(
        population_objective,
        init_params=initial,
        random_seed=76_101,
        noise_std_start=0.0,
        noise_std_end=0.0,
    )

    assert scalar.diagnostics["generation_count"] == 2
    assert population.diagnostics["generation_count"] == 2
    assert population.diagnostics["evaluations_per_chain"] == 2

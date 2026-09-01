from __future__ import annotations

import jax.numpy as jnp
import numpy as np
import pytest

from lab.experiments.exp073 import optimizer, protocol


class _FakeObjective:
    max_time = 25.0
    n_params = 2

    def __init__(self) -> None:
        self.eval_count = 0
        self.time_elapsed = 0.0
        self.started = False
        self.algorithm_str = ""
        self.batch_sizes = []

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def set_space_mode(self, unbounded: bool) -> None:
        assert unbounded

    def set_seed(self, seed: int) -> None:
        self.seed = seed

    def random_params_unbounded(self, n_samples: int = 1, rng_key=None):
        del rng_key
        values = np.arange(n_samples * self.n_params, dtype=np.float32).reshape(n_samples, -1)
        return values[0] if n_samples == 1 else values

    def warmup_vmap_value_and_grad_aux(self, batch_size: int) -> None:
        assert not self.started
        self.warmup_size = batch_size

    def start_logging(self) -> None:
        self.started = True

    def vmap_value_and_grad_aux(self, params):
        values = np.asarray(params)
        self.batch_sizes.append(values.shape[0])
        self.eval_count += values.shape[0]
        self.time_elapsed += 5.0
        return jnp.asarray(np.sum(values**2, axis=1)), jnp.asarray(2 * values), {
            "is_feasible": jnp.ones(values.shape[0], dtype=bool)
        }


@pytest.mark.parametrize("population", protocol.POPULATION_SIZES)
def test_population_arm_uses_exactly_one_vmap_batch_of_the_frozen_size(population: int) -> None:
    objective = _FakeObjective()
    algorithm = optimizer.PopulationArchiveAdam(population)
    algorithm.optimize(
        objective,
        init_params=np.asarray([0.0, 0.0], dtype=np.float32),
        random_seed=protocol.OPTIMIZER_SEED,
    )
    assert objective.warmup_size == population
    assert set(objective.batch_sizes) == {population}
    assert algorithm.diagnostics["population_size"] == population
    assert algorithm.diagnostics["restart_events"] == []


def test_factory_rejects_population_outside_eight_sixteen_thirty_two() -> None:
    assert optimizer.make_algorithm(protocol.arm_for_population(32)).population_size == 32
    with pytest.raises(ValueError, match="population"):
        optimizer.PopulationArchiveAdam(24)

from __future__ import annotations

import jax.numpy as jnp
import numpy as np

from lab.experiments.exp072 import optimizer, protocol


class _FakeObjective:
    max_time = 100.0
    n_params = 3

    def __init__(self, *, improve: bool = True) -> None:
        self.eval_count = 0
        self.time_elapsed = 0.0
        self.started = False
        self.algorithm_str = ""
        self.batches: list[np.ndarray] = []
        self.improve = improve

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def set_space_mode(self, unbounded: bool) -> None:
        assert unbounded and not self.started

    def set_seed(self, seed: int) -> None:
        self.seed = seed

    def random_params_unbounded(self, n_samples: int = 1, rng_key=None):
        del rng_key
        values = np.arange(n_samples * self.n_params, dtype=np.float32).reshape(n_samples, self.n_params)
        return values[0] if n_samples == 1 else values

    def warmup_vmap_value_and_grad_aux(self, batch_size: int) -> None:
        assert batch_size == protocol.POPULATION_SIZE and not self.started

    def warmup_value_and_grad_aux(self) -> None:
        assert not self.started

    def start_logging(self) -> None:
        self.started = True

    def vmap_value_and_grad_aux(self, params):
        assert self.started
        values = np.asarray(params, dtype=np.float32)
        self.batches.append(values.copy())
        self.eval_count += values.shape[0]
        self.time_elapsed += 10.0
        offset = -0.01 * self.time_elapsed if self.improve else 0.0
        losses = np.sum(values**2, axis=1) + offset
        return jnp.asarray(losses), jnp.asarray(2.0 * values), {"is_feasible": jnp.ones(values.shape[0], dtype=bool)}

    def value_and_grad_aux(self, params):
        assert self.started
        values = np.asarray(params, dtype=np.float32)
        self.eval_count += 1
        self.time_elapsed += 10.0
        loss = float(np.sum(values**2))
        return loss, jnp.asarray(2.0 * values), {"is_feasible": True}


def test_parallel_adam_uses_one_vmap_clock_and_preserves_paired_chain_zero() -> None:
    objective = _FakeObjective()
    initial = np.asarray([0.25, -0.5, 0.75], dtype=np.float32)
    algorithm = optimizer.ParallelArchiveAdam(dynamic_restarts=False)
    algorithm.optimize(objective, init_params=initial, random_seed=protocol.OPTIMIZER_SEED)
    diagnostics = algorithm.diagnostics
    assert diagnostics["preclock_eval_count"] == 0
    assert diagnostics["population_size"] == 8
    assert np.array_equal(objective.batches[0][0], initial)
    assert all(batch.shape == (8, 3) for batch in objective.batches)
    assert objective.eval_count == 8 * len(objective.batches)
    assert [event["threshold"] for event in diagnostics["reset_events"]] == [0.2, 0.6]
    assert all(event["reanchored_chain_count"] == 8 for event in diagnostics["reset_events"])
    assert diagnostics["restart_events"] == []


def test_stagnation_restart_is_per_chain_audited_and_preserves_global_archive() -> None:
    objective = _FakeObjective(improve=False)
    algorithm = optimizer.ParallelArchiveAdam(dynamic_restarts=True)
    algorithm.optimize(
        objective,
        init_params=np.asarray([0.0, 0.0, 0.0], dtype=np.float32),
        random_seed=protocol.OPTIMIZER_SEED,
    )
    diagnostics = algorithm.diagnostics
    assert diagnostics["restart_events"]
    assert all(event["chain_indices"] for event in diagnostics["restart_events"])
    kinds = {kind for event in diagnostics["restart_events"] for kind in event["kinds"]}
    assert kinds == {"fresh", "elite_perturbation"}
    assert diagnostics["finite_feasible_elite"] is True
    assert diagnostics["best_feasible_loss"] == 0.0


def test_factory_freezes_control_and_both_parallel_variants() -> None:
    assert optimizer.make_algorithm(protocol.CONTROL).population_size == 1
    assert optimizer.make_algorithm(protocol.PARALLEL).dynamic_restarts is False
    assert optimizer.make_algorithm(protocol.PARALLEL_RESTART).dynamic_restarts is True

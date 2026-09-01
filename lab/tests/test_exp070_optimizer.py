from __future__ import annotations

import cma
import numpy as np
import pytest

from lab.experiments.exp070 import optimizer


class _FakeStrategy:
    option_history = []

    def __init__(self, mean, sigma, options):
        del sigma
        self.mean = np.asarray(mean)
        self.pop = int(options["popsize"])
        self.option_history.append(dict(options))

    def ask(self):
        return [
            np.clip(self.mean + (index - self.pop / 2) * 0.001, 0.01, 0.99)
            for index in range(self.pop)
        ]

    def tell(self, candidates, losses):
        self.mean = np.asarray(candidates[int(np.argmin(losses))])

    def stop(self):
        return False


class _FakeObjective:
    bounds = np.asarray([[0.0, 0.0], [1.0, 1.0]])
    n_params = 2
    max_time = 100.0

    def __init__(self):
        self.time_elapsed = 0.0
        self.eval_count = 0
        self.started = False
        self.unbounded = False

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.max_time

    def set_space_mode(self, unbounded):
        assert not self.started
        self.unbounded = unbounded

    def set_seed(self, seed):
        self.seed = seed

    def warmup_vmap_value_aux(self, batch_size):
        assert batch_size == 20 and not self.started

    def warmup_value_and_grad_aux(self):
        assert not self.started

    def start_logging(self):
        self.started = True

    def vmap_value_aux(self, params):
        assert self.started and self.unbounded
        values = np.sum(np.square(np.asarray(params)), axis=1)
        self.eval_count += len(values)
        self.time_elapsed += 30.0
        return values, {"is_feasible": np.ones(len(values), dtype=bool)}

    def value_and_grad_aux(self, params):
        assert self.started and self.unbounded
        values = np.asarray(params)
        self.eval_count += 1
        self.time_elapsed += 20.0
        return float(np.sum(values**2)), 2.0 * values, {"is_feasible": True}


def test_bipop_adam_uses_one_clock_and_feasible_elite(monkeypatch) -> None:
    _FakeStrategy.option_history.clear()
    monkeypatch.setattr(optimizer.cma, "CMAEvolutionStrategy", _FakeStrategy)
    objective = _FakeObjective()
    algorithm = optimizer.BIPOPAdam()
    algorithm.optimize(objective, init_params=np.asarray([0.4, -0.4]), random_seed=70101)
    assert algorithm.diagnostics["preclock_eval_count"] == 0
    assert algorithm.diagnostics["switch_scored_seconds"] == pytest.approx(30.0)
    assert algorithm.diagnostics["bipop_evaluations"] == 20
    assert algorithm.diagnostics["finite_feasible_elite"] is True
    assert _FakeStrategy.option_history[0]["seed"] == 70101
    assert objective.time_elapsed >= objective.max_time


def test_real_pycma_seed_replays_the_first_population() -> None:
    options = optimizer.BIPOPAdam._options(20, 70101)
    first = np.asarray(cma.CMAEvolutionStrategy([0.5] * 5, 0.3, options).ask())
    second = np.asarray(cma.CMAEvolutionStrategy([0.5] * 5, 0.3, options).ask())
    assert second == pytest.approx(first)


def test_bipop_adam_fails_without_a_feasible_cma_elite(monkeypatch) -> None:
    class InfeasibleObjective(_FakeObjective):
        def vmap_value_aux(self, params):
            values, _ = super().vmap_value_aux(params)
            return values, {"is_feasible": np.zeros(len(values), dtype=bool)}

    monkeypatch.setattr(optimizer.cma, "CMAEvolutionStrategy", _FakeStrategy)
    with pytest.raises(RuntimeError, match="no finite feasible elite"):
        optimizer.BIPOPAdam().optimize(
            InfeasibleObjective(), init_params=np.asarray([0.4, -0.4]), random_seed=70101
        )


def test_bipop_keeps_the_final_cma_run_active_until_twenty_five_percent(monkeypatch) -> None:
    class FastPopulationObjective(_FakeObjective):
        max_time = 1200.0

        def vmap_value_aux(self, params):
            values, aux = super().vmap_value_aux(params)
            self.time_elapsed -= 29.0
            return values, aux

        def value_and_grad_aux(self, params):
            result = super().value_and_grad_aux(params)
            self.time_elapsed += 80.0
            return result

    monkeypatch.setattr(optimizer.cma, "CMAEvolutionStrategy", _FakeStrategy)
    algorithm = optimizer.BIPOPAdam()
    algorithm.optimize(
        FastPopulationObjective(), init_params=np.asarray([0.4, -0.4]), random_seed=70101
    )
    assert algorithm.diagnostics["switch_scored_seconds"] >= 300.0

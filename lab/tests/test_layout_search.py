import json
import time
from types import SimpleNamespace

import numpy as np
import pytest

from lab.layout_search.geometry import initialize, mutate_layout, properties, step_sizes
from lab.layout_search.algorithm import LayoutSearch, METHODS
from lab.layout_search.driver import validate_arm
from lab.qn_portfolio.batched_lbfgsb import BatchedLBFGSB


def test_physical_scales_and_component_changes():
    pairs = [('m', 'reflectivity'), ('m', 'tuning'), ('s', 'db'), ('s', 'angle')]
    lb, ub = np.array([0., -360., 0., -180.]), np.array([1., 360., 10., 180.])
    names = properties(pairs)
    assert np.allclose(step_sizes(names, ub - lb) * (ub - lb), [.01, .02, .1, .1])
    rng = np.random.default_rng(5)
    u = initialize(rng, names, lb, ub)
    assert np.allclose(u[:4, 1], .5)
    children = mutate_layout(rng, u, pairs, lb, ub)
    assert np.all((children >= 0) & (children <= 1))
    for old, new in zip(u, children):
        changed = {pairs[i][0] for i in np.flatnonzero(old != new)}
        assert len(changed) <= 1


def test_evaluator_exception_unblocks_qn_workers():
    def broken(points):
        raise ValueError('evaluation failed')
    start = time.time()
    with pytest.raises(ValueError, match='evaluation failed'):
        BatchedLBFGSB(broken, 2).run(np.full((8, 2), .5))
    assert time.time() - start < 2


class AnalyticObjective:
    bounds = np.array([[0., -360.], [1., 360.]])
    optimization_pairs = [('m', 'reflectivity'), ('m', 'tuning')]
    max_time = .06
    def __init__(self):
        self.eval_count, self.time_steps = 0, []
    def set_space_mode(self, value):
        assert value is False
    def warmup_vmap_value_and_grad_aux(self, batch_size):
        assert batch_size == 8
    def start_logging(self):
        self.start = time.time()
    @property
    def time_elapsed(self):
        return time.time() - self.start
    @property
    def time_left(self):
        return max(0, self.max_time - self.time_elapsed)
    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.max_time
    def vmap_value_and_grad_aux(self, x):
        time.sleep(.001)
        self.eval_count += len(x)
        self.time_steps.append(self.time_elapsed)
        target = np.array([.3, 0.])
        return np.sum((x - target) ** 2, axis=1), 2 * (x - target), {'is_feasible': np.ones(len(x), bool)}


@pytest.mark.parametrize('method', METHODS)
def test_public_objective_loop_completes_and_retains_design(method):
    obj = AnalyticObjective()
    result = LayoutSearch(method).optimize(obj, random_seed=9)
    assert obj.budget_exceeded and obj.eval_count > 8
    assert np.isfinite(result['best_feasible_loss'])
    assert len(result['best_bounded']) == 2


def test_successor_gate_reconstructs_only_timely_feasible_scores(tmp_path):
    row = dict(budget_seconds=10, elapsed_seconds=10.1, best_feasible_loss=.2, eval_count=24)
    (tmp_path / 'result.json').write_text(json.dumps(row))
    (tmp_path / 'best.json').write_text('{}')
    np.savez(tmp_path / 'evaluations.npz', losses=[[.2, -.5], [.1, .5]],
             feasible=[[True, False], [True, True]], times=[9, 11])
    assert validate_arm(tmp_path, 10)['best_feasible_loss'] == .2
    row['best_feasible_loss'] = .1
    (tmp_path / 'result.json').write_text(json.dumps(row))
    with pytest.raises(ValueError, match='endpoint'):
        validate_arm(tmp_path, 10)


def test_unlogged_last_call_cannot_replace_logged_best():
    class LateObjective(AnalyticObjective):
        max_time = 1.0
        def __init__(self):
            super().__init__()
            self.calls = 0
        def vmap_value_and_grad_aux(self, x):
            self.calls += 1
            if self.calls == 1:
                self.eval_count += len(x)
                self.time_steps.append(.001)
                return np.ones(8), np.zeros_like(x), {'is_feasible': np.ones(8, bool)}
            self.start = time.time() - 2
            return np.zeros(8), np.zeros_like(x), {'is_feasible': np.ones(8, bool)}
    obj = LateObjective()
    row = LayoutSearch('fresh-adam').optimize(obj)
    assert obj.calls == 2 and row['best_feasible_loss'] == 1.0
    assert len(row['curve']) == 1


def test_optical_derivative_bounds_remain_interior():
    from lab.layout_search.algorithm import MARGIN
    seen = []
    def tilted(points):
        seen.append(points.copy())
        return points.sum(axis=1), np.ones_like(points), np.ones(len(points), bool)
    out = BatchedLBFGSB(tilted, 2, bounds=[(MARGIN, 1-MARGIN)] * 2).run(np.full((8, 2), .5))
    assert all(np.all(points >= MARGIN) and np.all(points <= 1-MARGIN) for points in seen)
    assert all(np.allclose(row[-1][1], MARGIN) for row in out)


def test_qualification_rejects_mostly_invalid_derivatives(tmp_path):
    row = dict(budget_seconds=10, elapsed_seconds=10.1, best_feasible_loss=.2,
               eval_count=8, invalid_gradients=8)
    (tmp_path / 'result.json').write_text(json.dumps(row))
    (tmp_path / 'best.json').write_text('{}')
    np.savez(tmp_path / 'evaluations.npz', losses=[[.2]], feasible=[[True]], times=[9])
    with pytest.raises(ValueError, match='unusable gradients'):
        validate_arm(tmp_path, 10, qualification=True)

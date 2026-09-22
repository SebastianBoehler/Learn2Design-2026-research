"""Actual adapters and both policies against an analytic, logging Objective."""
import hashlib
import json

import numpy as np
import pytest

from lab.architecture_search import basin_portfolio, quasi_newton
from lab.architecture_search.evaluation import BudgetDone, Evaluator


class QuadraticObjective:
    """Explicitly logged batched quadratic; the clock advances at every call."""
    def __init__(self, step=1., start=0., limit=14400.):
        self.time_elapsed = float(start)
        self.step = float(step)
        self.limit = float(limit)
        self.eval_count = 0
        self.time_steps = []
        self.loss_history = []
        self.is_feasible_history = []
        self.points = []
        self.gradient_calls = []
        self.corrupt_count = False
        self.refuse_next = False

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.limit

    def _call(self, points, gradient):
        if self.refuse_next:
            self.time_elapsed = self.limit
            self.refuse_next = False
            return np.zeros(len(points)), np.zeros_like(points), {
                'is_feasible': np.ones(len(points), dtype=bool), 'penalty': np.zeros(len(points))}
        assert not self.budget_exceeded
        x = np.asarray(points).copy()
        loss = np.square(x).sum(axis=1)
        feasible = x[:, 0] <= .5
        penalty = np.maximum(x[:, 0] - .5, 0.)
        self.time_elapsed += self.step
        self.eval_count += len(x) - int(self.corrupt_count)
        self.points.append(x)
        self.gradient_calls.append(gradient)
        # Logged completion differs from observed host time: adapter must preserve it.
        self.time_steps.append(self.time_elapsed - .125)
        self.loss_history.append(loss.copy())
        self.is_feasible_history.append(feasible.copy())
        return loss, 2 * x, {'is_feasible': feasible, 'penalty': penalty}

    def vmap_value_aux(self, points):
        loss, _, aux = self._call(points, False)
        return loss, aux

    def vmap_value_and_grad_aux(self, points):
        return self._call(points, True)


def replay(directory, summary, objective):
    shards = []
    for receipt in summary['evaluation_shards']:
        path = directory / receipt['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256']
        with np.load(path) as stored:
            arrays = {key: stored[key].copy() for key in stored.files}
        for name, value in arrays.items():
            identity = receipt['arrays'][name]
            assert hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest() == identity['sha256']
        shards.append(arrays)
    if not shards:
        return {}
    rows = {key: np.concatenate([shard[key] for shard in shards]) for key in shards[0]}
    np.testing.assert_array_equal(rows['points'], np.concatenate(objective.points))
    np.testing.assert_array_equal(rows['loss'], np.square(rows['points']).sum(axis=1))
    np.testing.assert_array_equal(rows['feasible'], rows['points'][:, 0] <= .5)
    np.testing.assert_array_equal(rows['penalty'], np.maximum(rows['points'][:, 0] - .5, 0.))
    expected_times = np.concatenate([np.full(len(x), t) for x, t in zip(objective.points, objective.time_steps)])
    np.testing.assert_array_equal(rows['seconds'], expected_times)
    mask = rows['gradient_call']
    np.testing.assert_array_equal(rows['grad'][mask], 2 * rows['points'][mask])
    assert np.isnan(rows['grad'][~mask]).all()
    assert len(rows['points']) == summary['actual_evaluations'] == objective.eval_count
    return rows


def test_padding_counts_and_all_logged_trials_independent_of_solver_acceptance(tmp_path):
    objective = QuadraticObjective(step=2.)
    evaluator = Evaluator(objective, tmp_path)
    points = np.array([[.1, .2], [.4, -.3], [1., 2.]])
    batch = evaluator.evaluate(points, gradients=True)
    np.testing.assert_array_equal(batch.loss, np.square(points).sum(axis=1))
    assert batch.grad.shape == points.shape
    # The caller rejects this whole proposal, but its feasible best must survive.
    assert evaluator.archive.best_loss == pytest.approx(.05)
    np.testing.assert_array_equal(evaluator.archive.best_params, points[0])
    evaluator.evaluate(np.array([[2., 2.]]), gradients=False)
    summary = evaluator.close()
    assert summary['requested_evaluations'] == 4
    assert summary['actual_evaluations'] == 12
    assert summary['padding_evaluations'] == 8
    rows = replay(tmp_path, summary, objective)
    np.testing.assert_array_equal(rows['points'][3], points[-1])
    assert evaluator.archive.best_loss == pytest.approx(.05)


def test_midbatch_exhaustion_retains_completed_chunks_only(tmp_path):
    objective = QuadraticObjective(step=1., limit=1.)
    evaluator = Evaluator(objective, tmp_path)
    with pytest.raises(BudgetDone):
        evaluator.evaluate(np.zeros((9, 2)), gradients=True)
    summary = evaluator.close()
    assert summary['calls'] == 1
    assert summary['actual_evaluations'] == summary['requested_evaluations'] == 4
    assert len(objective.points) == 1
    assert evaluator.archive.best_loss == 0.
    replay(tmp_path, summary, objective)


def test_objective_refusal_logs_no_fabricated_result(tmp_path):
    objective = QuadraticObjective()
    objective.refuse_next = True
    evaluator = Evaluator(objective, tmp_path)
    with pytest.raises(BudgetDone):
        evaluator.evaluate(np.ones((2, 2)), gradients=False)
    summary = evaluator.close()
    assert summary['actual_evaluations'] == summary['requested_evaluations'] == 0
    assert summary['evaluation_shards'] == []
    assert evaluator.archive.best_params is None


def test_broken_objective_count_is_a_hard_error(tmp_path):
    objective = QuadraticObjective()
    objective.corrupt_count = True
    evaluator = Evaluator(objective, tmp_path)
    with pytest.raises(ValueError, match='accounting differs'):
        evaluator.evaluate(np.zeros((4, 2)), gradients=True)
    summary = evaluator.close()
    assert summary['actual_evaluations'] == 0
    assert summary['evaluation_shards'] == []


def test_multiple_shards_replay_exact_points_losses_gradients_and_times(tmp_path):
    objective = QuadraticObjective()
    evaluator = Evaluator(objective, tmp_path)
    points = np.arange(4102, dtype=float).reshape(2051, 2) / 1000.
    evaluator.evaluate(points, gradients=False)
    summary = evaluator.close()
    assert len(summary['evaluation_shards']) == 2
    assert summary['requested_evaluations'] == 2051
    assert summary['actual_evaluations'] == 2056
    rows = replay(tmp_path, summary, objective)
    np.testing.assert_array_equal(rows['points'][:2051], points)
    assert len(rows['seconds']) == 2056


def policy_inputs():
    starts = np.linspace(.2, 1.4, 48).reshape(16, 3)
    candidates = np.linspace(-1., 1., 3072).reshape(1024, 3)
    merits = np.square(candidates).sum(axis=1)
    return starts, candidates, merits


def run_policy(policy, directory, step):
    objective = QuadraticObjective(step=step, start=100.)
    evaluator = Evaluator(objective, directory)
    try:
        policy.run(evaluator, *policy_inputs(), np.random.default_rng(17))
    except BudgetDone:
        assert objective.budget_exceeded
    finally:
        summary = evaluator.close()
    rows = replay(directory, summary, objective)
    events = [json.loads(line) for line in (directory / 'events.jsonl').read_text().splitlines()]
    valid = rows['feasible'] & (rows['seconds'] <= 14400.)
    assert evaluator.archive.best_loss == rows['loss'][valid].min()
    return objective, summary, events, rows


def test_basin_policy_through_real_evaluator_preserves_cohort_state(tmp_path):
    objective, summary, events, _ = run_policy(basin_portfolio, tmp_path, step=300.)
    replacements = [event for event in events if event['event'] == 'basin_replacement']
    assert len(replacements) == 2
    assert [event['event_seconds'] for event in replacements] == [3700., 7300.]
    assert objective.budget_exceeded
    for event in replacements:
        assert event['minimum_lifetime'] >= 3600.
        receipt = event['retained']
        assert receipt['file'] in summary['retained']
        with np.load(tmp_path / receipt['file']) as state:
            survivor = state['survivors']
            assert set(basin_portfolio.ANCHORS).issubset(survivor)
            assert len(state['replaced']) == 4
            for key in state.files:
                if key.startswith('before_'):
                    np.testing.assert_array_equal(state[key][survivor], state[key.replace('before_', 'after_')][survivor])
            np.testing.assert_array_equal(state['proposals'], state['parents'] + .4 * state['noise'])
    with np.load(tmp_path / summary['retained']['basin-final.npz']['file']) as state:
        np.testing.assert_array_equal(state['birth'][basin_portfolio.ANCHORS], np.full(8, 100.))
        assert (state['age'][basin_portfolio.ANCHORS] > 2).all()


def test_quasi_newton_policy_through_real_evaluator_improves_quadratic(tmp_path):
    _, summary, events, rows = run_policy(quasi_newton, tmp_path, step=100.)
    assert any(event['event'] == 'qn_iteration' and event['accepted'] for event in events)
    assert any(event['event'] == 'qn_iteration' and event['curvature_admitted'] for event in events)
    assert summary['requested_evaluations'] > 8
    assert rows['loss'][rows['feasible']].min() < 1e-12
    assert rows['gradient_call'].any() and (~rows['gradient_call']).any()

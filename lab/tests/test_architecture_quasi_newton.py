"""Curvature mathematics and complete batched search behavior on analytic cases."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.architecture_search.quasi_newton import lbfgs_direction, update_history, run


def test_two_loop_matches_dense_inverse_bfgs_with_same_initial_scaling():
    rng = np.random.default_rng(2)
    hessian = np.diag([1., 3., 9.])
    history = []
    for _ in range(5):
        s = rng.normal(size=3)
        assert update_history(history, s, hessian @ s)
    s, y = history[-1]
    dense = np.eye(3) * np.dot(s, y) / np.dot(y, y)
    for s, y in history:
        rho = 1 / np.dot(s, y)
        left = np.eye(3) - rho * np.outer(s, y)
        dense = left @ dense @ left.T + rho * np.outer(s, s)
    gradient = rng.normal(size=3)
    direction, reset = lbfgs_direction(gradient, history, max_direction=100.)
    np.testing.assert_allclose(direction, -dense @ gradient, rtol=1e-12, atol=1e-12)
    assert not reset


def test_bad_curvature_clears_only_its_own_history():
    histories = [[], []]
    for history in histories:
        assert update_history(history, np.ones(2), np.ones(2))
    assert not update_history(histories[0], np.ones(2), -np.ones(2))
    assert histories[0] == [] and len(histories[1]) == 1
    assert not update_history(histories[1], np.ones(2), np.array([np.nan, 1.]))
    assert histories[1] == []


def test_history_is_bounded_copied_and_direction_capped():
    history = []
    s = np.ones(2)
    for i in range(12):
        assert update_history(history, s, s * (i + 1))
    assert len(history) == 8
    s[:] = 42
    np.testing.assert_array_equal(history[0][0], np.ones(2))
    direction, reset = lbfgs_direction(np.array([100., -20.]), history)
    assert not reset and np.max(np.abs(direction)) <= .5
    assert np.dot(direction, np.array([100., -20.])) < 0


def test_corrupt_curvature_direction_explicitly_requests_reset():
    direction, reset = lbfgs_direction(np.array([2., -1.]),
                                      [(np.ones(2), -np.ones(2))])
    assert reset
    np.testing.assert_allclose(direction, [-.5, .25])
    with pytest.raises(ValueError, match='finite gradient'):
        lbfgs_direction(np.array([np.inf]), [])


class AnalyticEvaluator:
    def __init__(self, function, calls=1000):
        self.function = function
        self.limit = calls
        self.calls = []
        self.events = []
        self.best = np.inf
        self.elapsed = 0.

    @property
    def exhausted(self):
        return len(self.calls) >= self.limit

    def evaluate(self, points, gradients=False):
        assert not self.exhausted
        points = np.asarray(points)
        loss, grad = self.function(points)
        self.calls.append((points.copy(), gradients))
        self.elapsed += 1.
        self.best = min(self.best, float(np.min(loss)))
        return SimpleNamespace(loss=loss, grad=grad if gradients else None,
                               feasible=np.ones(len(points), dtype=bool),
                               penalty=np.zeros(len(points)))

    def record(self, event, **fields):
        self.events.append((event, fields))


def inputs():
    rng = np.random.default_rng(42)
    candidates = rng.uniform(-2, 2, (1024, 2))
    starts = candidates[:16].copy()
    return starts, candidates, np.arange(1024, dtype=float), rng


def quadratic(points):
    shifted = points - np.array([.2, -.3])
    scale = np.array([1., 40.])
    return np.sum(scale * shifted**2, axis=1), 2 * scale * shifted


def rosenbrock(points):
    x, y = points.T
    residual = y - x*x
    loss = (1-x)**2 + 100*residual**2
    grad = np.column_stack((-2*(1-x)-400*x*residual, 200*residual))
    return loss, grad


@pytest.mark.parametrize('function,tolerance,calls',
                         [(quadratic, 1e-16, 300), (rosenbrock, 1e-8, 1500)])
def test_population_converges_and_logs_batched_trials(function, tolerance, calls):
    evaluator = AnalyticEvaluator(function, calls)
    run(evaluator, *inputs())
    assert evaluator.exhausted
    assert evaluator.best < tolerance
    assert any(len(points) > 1 and not gradients for points, gradients in evaluator.calls)
    assert any(event == 'qn_iteration' and data['curvature_admitted']
               for event, data in evaluator.events)
    assert all(len(points) <= 8 for points, _ in evaluator.calls)


def test_three_failed_lines_restart_unused_stable_screen_candidates():
    def inconsistent(points):
        return np.ones(len(points)), np.ones_like(points)
    evaluator = AnalyticEvaluator(inconsistent, calls=27)
    args = inputs()
    run(evaluator, *args)
    restarts = [data for event, data in evaluator.events if event == 'qn_restart']
    assert len(restarts) == 1
    assert restarts[0]['iteration'] == 3
    assert [item['candidate_index'] for item in restarts[0]['replacements']] == list(range(8, 16))
    # Initial gradients, 24 line-search calls, replacement gradients, one trial.
    assert [i for i, (_, gradients) in enumerate(evaluator.calls) if gradients] == [0, 25]


def test_armijo_trials_are_not_taken_as_unchecked_state_transitions():
    evaluator = AnalyticEvaluator(quadratic, calls=35)
    run(evaluator, *inputs())
    for event, data in evaluator.events:
        if event == 'qn_iteration':
            assert all(data['alpha'][slot] in [2.**-i for i in range(8)]
                       for slot in data['accepted'])
    # Accepted gradients require a prior trial; declared restarts use screen points.
    _, candidates, _, _ = inputs()
    restarted = [candidates[item['candidate_index']]
                 for event, data in evaluator.events if event == 'qn_restart'
                 for item in data['replacements']]
    seen = []
    for points, gradients in evaluator.calls:
        if gradients and seen:
            for point in points:
                assert any(np.array_equal(point, trial) for trial in seen + restarted)
        if not gradients:
            seen.extend(points)


def test_budget_exception_propagates_without_retry():
    class StopNow(Exception):
        pass
    class BudgetEvaluator(AnalyticEvaluator):
        def evaluate(self, points, gradients=False):
            if self.calls:
                raise StopNow()
            return super().evaluate(points, gradients)
    evaluator = BudgetEvaluator(quadratic)
    with pytest.raises(StopNow):
        run(evaluator, *inputs())
    assert len(evaluator.calls) == 1

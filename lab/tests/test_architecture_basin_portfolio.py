"""Cohort replay, minimum lifetime and protected optimizer state contracts."""
from types import SimpleNamespace

import numpy as np
import pytest

from lab.architecture_search.basin_portfolio import (
    ANCHORS, SCOUTS, Population, adam_step, observe, replace_scouts, run,
)


def inputs():
    starts = np.arange(48, dtype=float).reshape(16, 3) / 100.
    candidates = np.arange(3072, dtype=float).reshape(1024, 3) / 1000.
    return starts, candidates, np.arange(1024, dtype=float)


def populated():
    starts, _, _ = inputs()
    p = Population.create(starts)
    p.m[:] = .13
    p.v[:] = .31
    p.age[:] = np.arange(16) + 9
    p.archive_merit[:] = np.arange(16, dtype=float)
    p.feasible_loss[:] = np.arange(16, dtype=float) + .1
    return p


def test_exact_four_worst_scouts_and_entire_survivor_state_preserved():
    p = populated()
    _, candidates, merits = inputs()
    arrays, metadata = replace_scouts(p, candidates, merits, np.random.default_rng(42), 3600.1, 3600.)
    np.testing.assert_array_equal(arrays['replaced'], [15, 13, 11, 9])
    assert set(ANCHORS).issubset(arrays['survivors'])
    assert metadata['minimum_lifetime'] == 3600.1
    for name in vars(p):
        np.testing.assert_array_equal(arrays['before_' + name][arrays['survivors']],
                                      arrays['after_' + name][arrays['survivors']])
    for name in ('m', 'v', 'age'):
        assert not np.any(arrays['after_' + name][arrays['replaced']])
    np.testing.assert_array_equal(p.x[arrays['replaced']], arrays['proposals'])
    np.testing.assert_array_equal(arrays['proposals'], arrays['parents'] + .4 * arrays['noise'])
    assert np.isinf(p.archive_merit[arrays['replaced']]).all()
    assert np.isinf(p.feasible_loss[arrays['replaced']]).all()


def test_second_event_uses_actual_birth_and_never_replaces_young_scouts():
    p = populated()
    _, candidates, merits = inputs()
    rng = np.random.default_rng(42)
    first, _ = replace_scouts(p, candidates, merits, rng, 3600.1, 3600.)
    second, meta = replace_scouts(p, candidates, merits, rng, 7200.05, 7200.)
    assert not set(first['replaced']) & set(second['replaced'])
    assert meta['minimum_lifetime'] >= 3600.
    np.testing.assert_array_equal(second['replaced'], [7, 5, 3, 1])
    with pytest.raises(ValueError, match='minimum lifetime'):
        replace_scouts(p, candidates, merits, rng, 7200.06, 7200.)


def test_finite_merit_parents_only_when_no_feasible_archive_exists():
    p = populated()
    p.feasible_loss[:] = np.inf
    _, candidates, merits = inputs()
    arrays, metadata = replace_scouts(p, candidates, merits, np.random.default_rng(4), 3600., 3600.)
    assert metadata['archive_parent_kind'] == 'finite_merit_no_feasible_archive'
    np.testing.assert_array_equal(arrays['archive_parent_indices'], [0, 1])
    p = populated()
    p.feasible_loss[:] = np.inf
    p.archive_merit[:] = np.inf
    with pytest.raises(ValueError, match='no finite refined archive'):
        replace_scouts(p, candidates, merits, np.random.default_rng(4), 3600., 3600.)


def test_parent_draw_replays_and_does_not_mutate_screen():
    _, candidates, merits = inputs()
    original = candidates.copy()
    a, _ = replace_scouts(populated(), candidates, merits, np.random.default_rng(9), 3600., 3600.)
    b, _ = replace_scouts(populated(), candidates, merits, np.random.default_rng(9), 3600., 3600.)
    for key in a:
        np.testing.assert_array_equal(a[key], b[key])
    assert len(set(a['screen_parent_indices'])) == 2
    assert (a['screen_parent_indices'] < 256).all()
    np.testing.assert_array_equal(candidates, original)
    expected_rng = np.random.default_rng(9)
    np.testing.assert_array_equal(a['screen_parent_indices'], expected_rng.choice(np.arange(256), 2, replace=False))
    np.testing.assert_array_equal(a['noise'], expected_rng.normal(size=(4, 3)))


def test_nonfinite_loss_cannot_enter_archive_and_feasibility_is_respected():
    p = Population.create(inputs()[0])
    loss = np.arange(16, dtype=float)
    loss[0] = np.nan
    feasible = np.ones(16, dtype=bool)
    feasible[1] = False
    observe(p, SimpleNamespace(loss=loss, feasible=feasible, penalty=np.ones(16)))
    assert np.isinf(p.archive_merit[0]) and np.isinf(p.feasible_loss[0])
    assert p.archive_merit[1] == 1001.
    assert np.isinf(p.feasible_loss[1])
    assert p.feasible_loss[2] == 2.
    old = p.arrays()
    observe(p, SimpleNamespace(loss=loss + 1, feasible=feasible, penalty=np.ones(16)))
    for key in ('archive_x', 'archive_merit', 'feasible_x', 'feasible_loss'):
        np.testing.assert_array_equal(getattr(p, key), old[key])


def test_adam_bias_correction_global_decay_and_nonfinite_gradient_audit():
    p = Population.create(np.zeros((16, 3)))
    g = np.ones((16, 3))
    g[0, 0] = np.nan
    assert adam_step(p, g, 0.) == 1
    assert p.x[0, 0] == 0.
    np.testing.assert_allclose(p.x[1:], -.2, atol=1e-7)
    assert (p.age == 1).all()
    p2 = Population.create(np.zeros((16, 3)))
    adam_step(p2, np.full((16, 3), 1e300), 14400.)
    np.testing.assert_allclose(p2.x, -.02, atol=1e-8)
    assert np.isfinite(p2.m).all() and np.isfinite(p2.v).all()


class FakeEvaluator:
    def __init__(self):
        self.elapsed = 100.
        self.times = iter([1000., 3700.1, 4500., 7300.05, 9000., 14400.])
        self.saved = {}
        self.events = []
        self.calls = []

    @property
    def exhausted(self):
        return self.elapsed >= 14400.

    def evaluate(self, points, gradients=True):
        assert gradients
        self.calls.append(points.copy())
        self.elapsed = next(self.times)
        return SimpleNamespace(loss=np.square(points).sum(axis=1), grad=2 * points,
                               feasible=np.ones(16, dtype=bool), penalty=np.zeros(16))

    def retain(self, name, arrays):
        assert name not in self.saved
        self.saved[name] = {k: v.copy() for k, v in arrays.items()}
        return {'name': name}

    def record(self, event, **details):
        self.events.append((event, details))


def test_full_loop_two_cohorts_no_late_replacements_and_full_retention():
    evaluator = FakeEvaluator()
    run(evaluator, *inputs(), np.random.default_rng(7))
    cohorts = [details for event, details in evaluator.events if event == 'basin_replacement']
    assert len(cohorts) == 2
    assert [x['event_seconds'] for x in cohorts] == [3700., 7300.]
    assert all(x['minimum_lifetime'] >= 3600. for x in cohorts)
    assert len(evaluator.calls) == 6
    assert set(evaluator.saved) == {'basin-initial', 'basin-cohort-0', 'basin-cohort-1', 'basin-final'}
    final = evaluator.saved['basin-final']
    np.testing.assert_array_equal(final['birth'][ANCHORS], np.full(8, 100.))
    np.testing.assert_array_equal(final['age'][ANCHORS], np.full(8, 6))
    assert np.all(final['birth'][SCOUTS] > 0)
    event, details = evaluator.events[-1]
    assert event == 'basin_finish' and details['replacements'] == 2


def test_budget_exception_retains_partial_state_without_new_evaluations():
    class BudgetDone(Exception):
        pass

    evaluator = FakeEvaluator()
    def exhausted_call(points, gradients=True):
        evaluator.elapsed = 14400.
        raise BudgetDone
    evaluator.evaluate = exhausted_call
    with pytest.raises(BudgetDone):
        run(evaluator, *inputs(), np.random.default_rng(7))
    assert 'basin-final' in evaluator.saved
    assert evaluator.events[-1][1]['iterations'] == 0

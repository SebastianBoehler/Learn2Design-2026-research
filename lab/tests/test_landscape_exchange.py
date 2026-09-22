"""Exact state migration and complete gradient/noise replay for EXCHANGE."""
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.architecture_search.evaluation import BudgetDone, Evaluator
from lab.landscape_search import exchange
from lab.landscape_search import exchange_state as es


def population():
    current = es.state(np.arange(48, dtype=float).reshape(16, 3) / 100)
    current.update(loss=np.arange(16, dtype=float), penalty=np.zeros(16),
                   feasible=np.ones(16, dtype=bool), grad=np.arange(48.).reshape(16, 3),
                   age=np.arange(16), v=np.arange(48.).reshape(16, 3) / 20)
    return current


def test_exchange_strict_merit_and_complete_state():
    current = population()
    current['loss'][4:8] = [-1, 20, 2, -5]
    current['feasible'][7] = False
    before = es.copy(current)
    evidence = es.exchange(current, 128)
    np.testing.assert_array_equal(evidence['accepted'], [True, False, False, False])
    for key in es.FIELDS:
        np.testing.assert_array_equal(current[key][0], before[key][4])
        np.testing.assert_array_equal(current[key][4], before[key][0])
        np.testing.assert_array_equal(current[key][[1, 2, 3, 5, 6, 7]],
                                      before[key][[1, 2, 3, 5, 6, 7]])
    np.testing.assert_array_equal(np.sort(current['lineage']), np.arange(16))
    np.testing.assert_array_equal(evidence['roles'], np.repeat([0, .25, 1, 2], 4))
    assert 'roles' not in current


def test_feasibility_dominates_and_infeasible_penalty_ties():
    current = population()
    current['feasible'][:4] = False
    current['feasible'][4:8] = [True, False, False, False]
    current['loss'][4] = 1e9
    current['penalty'][:4] = [0, 10, 10, 10]
    current['penalty'][4:8] = [1e9, 9, 10, 11]
    np.testing.assert_array_equal(es.exchange(current, 128)['accepted'], [True, True, False, False])


def test_invalid_scores_cannot_win():
    current = population()
    current['loss'][4:8] = [np.nan, np.inf, -1, -1]
    current['loss'][2:4] = [np.inf, np.nan]
    np.testing.assert_array_equal(es.exchange(current, 128)['accepted'], [False, False, True, True])


@pytest.mark.parametrize('wave,group', [(128, 1), (256, 2), (384, 3), (512, 1)])
def test_rotating_groups(wave, group):
    evidence = es.exchange(population(), wave)
    np.testing.assert_array_equal(evidence['hot'], np.arange(4) + 4 * group)


def test_rms_age_and_cached_gradient_follow_lineage():
    current = population()
    current['loss'][4] = -10
    before = es.copy(current)
    es.exchange(current, 128)
    es.update(current, 123., np.random.default_rng(3))
    assert current['age'][0] == before['age'][4] + 1
    np.testing.assert_array_equal(current['grad'][0], before['grad'][4])
    assert current['lineage'][0] == 4
    g = before['grad'][4] / np.linalg.norm(before['grad'][4])
    np.testing.assert_allclose(current['v'][0], .99 * before['v'][4] + .01 * g * g)


def test_extreme_gradients_clip_without_overflow_and_cold_noise():
    current = es.state(np.zeros((16, 3)))
    current['grad'][:] = np.finfo(float).max
    es.update(current, 0., np.random.default_rng(2))
    assert np.isfinite(current['x']).all()
    assert np.max(np.abs(current['x'][:4])) <= .5
    np.testing.assert_allclose(current['v'], np.full((16, 3), .01 / 3))
    # Zero-gradient cold slots stay exactly still; hot roles consume their own noise.
    current = es.state(np.zeros((16, 3)))
    es.update(current, 14400., np.random.default_rng(2))
    np.testing.assert_array_equal(current['x'][:4], 0.)
    assert np.any(current['x'][4:] != 0.)
    with pytest.raises(ValueError, match='nonfinite'):
        current['grad'][0, 0] = np.nan
        es.update(current, 0., np.random.default_rng(2))


class Objective:
    def __init__(self, calls):
        self.limit = calls
        self.calls = self.eval_count = 0
        self.time_steps = []
    @property
    def time_elapsed(self):
        return float(self.calls)
    @property
    def budget_exceeded(self):
        return self.calls >= self.limit
    def vmap_value_and_grad_aux(self, points):
        assert points.shape == (4, 3)
        self.calls += 1
        self.eval_count += 4
        self.time_steps.append(self.time_elapsed)
        return ((points * points).sum(axis=1), 2 * points,
                dict(is_feasible=np.ones(4, bool), penalty=np.zeros(4)))
    def vmap_value_aux(self, points):
        raise AssertionError('EXCHANGE must not make value-only calls')


def recorded(tmp_path, calls=512):
    obj = Objective(calls)
    starts = np.random.default_rng(13).normal(size=(16, 3))
    evaluator = Evaluator(obj, tmp_path)
    try:
        exchange.run(evaluator, starts, None, None, np.random.default_rng(37))
    except BudgetDone:
        assert obj.budget_exceeded
    evidence = evaluator.close()
    np.savez(tmp_path / 'selected-starts.npz', candidates=starts)
    row = dict(search_evidence=evidence, assignment=dict(proposal_seed=37),
               selected_starts=dict(file='selected-starts.npz'))
    return obj, row


@pytest.mark.parametrize('calls', [0, 1, 4, 6, 512, 514, 1024])
def test_full_batches_budget_boundaries_and_exact_replay(tmp_path, calls):
    obj, row = recorded(tmp_path, calls)
    report = exchange.validate(tmp_path, row)
    assert report['waves'] == calls // 4
    assert obj.calls == calls
    assert row['search_evidence']['calls'] == calls
    assert row['search_evidence']['padding_evaluations'] == 0
    assert row['search_evidence']['actual_evaluations'] == 4 * calls
    with np.load(tmp_path / 'exchange-final.npz') as final:
        np.testing.assert_array_equal(np.sort(final['current_lineage']), np.arange(16))


@pytest.mark.parametrize('target', ['state', 'gradient', 'clock', 'seed', 'starts', 'decision'])
def test_replay_rejects_tampering(tmp_path, target):
    _, row = recorded(tmp_path)
    if target == 'seed':
        row['assignment']['proposal_seed'] += 1
    elif target == 'clock':
        path = tmp_path / 'events.jsonl'
        events = [json.loads(line) for line in path.read_text().splitlines()]
        step = next(e for e in events if e['event'] == 'exchange_step')
        step['update_seconds'] = -1
        path.write_text(''.join(json.dumps(e) + '\n' for e in events))
    else:
        filename, key = {
            'state': ('exchange-transition-128.npz', 'after_age'),
            'decision': ('exchange-transition-128.npz', 'accepted'),
            'gradient': (row['search_evidence']['evaluation_shards'][0]['file'], 'grad'),
            'starts': ('selected-starts.npz', 'candidates'),
        }[target]
        path = tmp_path / filename
        with np.load(path) as saved:
            arrays = {name: saved[name].copy() for name in saved.files}
        if arrays[key].dtype.kind == 'b':
            arrays[key].flat[0] = not arrays[key].flat[0]
        else:
            arrays[key].flat[0] += .3 if arrays[key].dtype.kind == 'f' else 1
        np.savez(path, **arrays)
    with pytest.raises((ValueError, AssertionError)):
        exchange.validate(tmp_path, row)

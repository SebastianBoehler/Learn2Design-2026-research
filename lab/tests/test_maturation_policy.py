"""Complete-state maturation, real-clock timing, lottery and full raw replay."""
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.architecture_search.evaluation import BudgetDone, Evaluator
from lab.maturation_search import state as ms, solver


def inputs():
    candidates = np.random.default_rng(4).normal(size=(1024, 3))
    return candidates[:16].copy(), candidates, np.arange(1024, dtype=float)


def evaluated():
    starts, candidates, merits = inputs()
    current = ms.state(starts, 20.)
    current['m'][:] = np.arange(16)[:, None] + .2
    current['v'][:] = np.arange(16)[:, None] + .3
    current['age'][:] = np.arange(16)
    ms.observe(current, SimpleNamespace(loss=np.arange(16.), penalty=np.zeros(16),
                                      feasible=np.ones(16, bool)))
    return current, candidates, merits


def test_archives_keep_matching_preupdate_state():
    current, _, _ = evaluated()
    archive = ms.state(current['x'], 20.)
    expected = ms.copy(current)
    ms.improve(archive, current)
    ms.update(current, np.ones_like(current['x']), 42., np.random.default_rng(9))
    for key in ms.FIELDS:
        np.testing.assert_array_equal(archive[key], expected[key])
    assert not current['valid'].any()


def test_birth_full_migration_reset_both_pair_scores_and_unique_screen():
    current, candidates, merits = evaluated()
    archive, before = ms.copy(current), ms.copy(current)
    used = ms.initial_usage(current['x'], candidates, merits)
    pair, protected, data = solver.birth(current, archive, candidates, merits, used,
                                        np.random.default_rng(2), 3620.)
    assert len(protected) == 2
    assert not pair['valid'].any()
    for key in ms.FIELDS:
        np.testing.assert_array_equal(current[key][:8], before[key][:8])
        np.testing.assert_array_equal(current[key][8:12], before[key][8:12])
    np.testing.assert_array_equal(current['lineage'][12:], np.arange(16, 20))
    np.testing.assert_array_equal(current['age'][12:], 0)
    np.testing.assert_array_equal(current['m'][12:], 0)
    np.testing.assert_array_equal(data['screen_indices'], [-1, -1, 16, 17])
    np.testing.assert_allclose(np.sqrt(np.mean(data['displacements'][:2] ** 2, axis=1)), .4)
    assert data['parent_lineages'][0] != data['parent_lineages'][1]
    assert len(np.unique(current['lineage'])) == 16


def test_admission_lottery_ignores_rank_other_pairs_keep_or_promote():
    current, candidates, merits = evaluated()
    archive = ms.copy(current)
    used = ms.initial_usage(current['x'], candidates, merits)
    pair, _, _ = solver.birth(current, archive, candidates, merits, used,
                             np.random.default_rng(2), 3620.)
    pair = ms.copy(current)
    pair['valid'][:] = pair['feasible'][:] = True
    pair['loss'][8:12], pair['loss'][12:16] = 10., [5., 20., 5., 20.]
    pair['m'][14], pair['v'][14], pair['age'][14] = 123., 456., 17
    before = ms.copy(current)
    data = solver.admit(current, archive, pair, np.array([0, 3]), candidates,
                        merits, used, np.random.default_rng(8), 7240.)
    np.testing.assert_array_equal(data['winners'], [9, 14])
    np.testing.assert_array_equal(current['m'][10], 123.)
    np.testing.assert_array_equal(current['v'][10], 456.)
    assert current['age'][10] == 17
    assert current['lineage'][10] == before['lineage'][14]
    for key in ms.FIELDS:
        keep = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 15])
        np.testing.assert_array_equal(current[key][keep], before[key][keep])
    assert len(np.unique(current['lineage'])) == 16
    np.testing.assert_array_equal(current['lineage'][[13, 14]], [20, 21])


def test_feasibility_order_penalty_and_stable_ties():
    current, _, _ = evaluated()
    current['feasible'][8:] = False
    current['penalty'][8:] = [9, 3, 3, 5, 0, 0, 0, 0]
    current['feasible'][8] = True
    current['loss'][8] = 1e9
    np.testing.assert_array_equal(ms.ranked(current, np.arange(8, 12)), [8, 9, 10, 11])
    same = ms.copy(current)
    assert not ms.better(same, current).any()
    same['penalty'][9] = 2
    assert ms.better(same, current)[9]
    same['loss'][8] = np.nan
    same['valid'][8] = False
    assert not ms.better(same, current)[8]


def test_screen_duplicate_exclusion_and_invalid_inputs():
    starts, candidates, merits = inputs()
    candidates[16] = candidates[0]
    candidates[18] = candidates[17]
    used = ms.initial_usage(starts, candidates, merits)
    assert ms.next_screen(candidates, merits, used) == 17
    assert used[18]
    assert ms.next_screen(candidates, merits, used) == 19
    with pytest.raises(ValueError, match='unused'):
        ms.next_screen(candidates, np.full(1024, np.inf), used)
    with pytest.raises(ValueError, match='gradient'):
        ms.update(ms.state(starts, 0), np.full_like(starts, np.nan), 2., np.random.default_rng(4))
    with pytest.raises(ValueError, match='initial clock'):
        ms.state(starts, np.nan)
    current = ms.state(starts, 0)
    ms.update(current, np.full_like(starts, np.finfo(float).max), 2., np.random.default_rng(4))
    assert np.isfinite(current['x']).all()


class Objective:
    def __init__(self, calls, delta=200.):
        self.limit, self.delta, self.extra = calls, delta, 0.
        self.calls = self.eval_count = 0
        self.time_steps = []
    @property
    def time_elapsed(self):
        return 100. + self.calls * self.delta + self.extra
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
        raise AssertionError('MATURE must use gradients only')


class TimedEvaluator(Evaluator):
    def retain(self, name, arrays):
        value = super().retain(name, arrays)
        self.obj.extra += .3
        return value
    def record(self, event, **data):
        self.obj.extra += .1
        super().record(event, **data)


def recorded(directory, calls=70):
    starts, candidates, merits = inputs()
    obj = Objective(calls)
    evaluator = TimedEvaluator(obj, directory)
    try:
        solver.run(evaluator, starts, candidates, merits, np.random.default_rng(37))
    except BudgetDone:
        assert obj.budget_exceeded
    evidence = evaluator.close()
    np.savez(directory / 'selected-starts.npz', candidates=starts)
    np.savez(directory / 'initial-screen.npz', candidates=candidates, merits=merits)
    return obj, dict(search_evidence=evidence, assignment=dict(proposal_seed=37),
                    selected_starts=dict(file='selected-starts.npz'),
                    initial_screen=dict(file='initial-screen.npz'))


@pytest.mark.parametrize('calls,phase', [(0, 0), (1, 0), (18, 0), (21, 1), (40, 2), (70, 2)])
def test_exact_replay_partial_budget_and_maturation_clock(tmp_path, calls, phase):
    obj, row = recorded(tmp_path, calls)
    report = solver.validate(tmp_path, row)
    assert report['waves'] == calls // 4
    assert report['phase'] == phase
    assert row['search_evidence']['calls'] == calls
    assert row['search_evidence']['padding_evaluations'] == 0
    assert obj.eval_count == 4 * calls
    events = [json.loads(line) for line in (tmp_path / 'events.jsonl').read_text().splitlines()]
    start = next(e for e in events if e['event'] == 'mature_start')
    assert start['seconds'] > start['local_started_seconds']
    if phase == 2:
        admission = next(e for e in events if e['event'] == 'mature_admission')
        assert admission['minimum_lifetime'] >= 3600.
        assert report['second_due'] == report['birth_seconds'] + 3600.
        assert report['second_due'] > start['local_started_seconds'] + 7200.


@pytest.mark.parametrize('field', ['state', 'lottery', 'clock', 'seed', 'gradient', 'screen'])
def test_replay_rejects_tampering(tmp_path, field):
    _, row = recorded(tmp_path)
    if field == 'seed':
        row['assignment']['proposal_seed'] += 1
    elif field == 'clock':
        path = tmp_path / 'events.jsonl'
        events = [json.loads(line) for line in path.read_text().splitlines()]
        next(e for e in events if e['event'] == 'mature_step')['update_seconds'] = -1
        path.write_text(''.join(json.dumps(e) + '\n' for e in events))
    else:
        filename, key = {'state': ('mature-admission.npz', 'after_m'),
            'lottery': ('mature-birth.npz', 'protected'),
            'gradient': (row['search_evidence']['evaluation_shards'][0]['file'], 'grad'),
            'screen': ('initial-screen.npz', 'candidates')}[field]
        with np.load(tmp_path / filename) as saved:
            arrays = {name: saved[name].copy() for name in saved.files}
        arrays[key].flat[0] += 1
        np.savez(tmp_path / filename, **arrays)
    with pytest.raises((ValueError, AssertionError)):
        solver.validate(tmp_path, row)


@pytest.mark.parametrize('parent_valid,trial_valid,child_penalty,expected', [
    (False, True, 9., 13), (True, False, 0., 9), (True, True, 5., 9),
    (True, True, 4., 13), (False, False, 0., None)])
def test_admission_finite_penalty_order_and_no_valid_winner(
        parent_valid, trial_valid, child_penalty, expected):
    current, candidates, merits = evaluated()
    archive = ms.copy(current)
    used = ms.initial_usage(current['x'], candidates, merits)
    pair, _, _ = solver.birth(current, archive, candidates, merits, used,
                             np.random.default_rng(2), 3620.)
    pair = ms.copy(current)
    pair['valid'][:] = True
    pair['feasible'][:] = False
    pair['penalty'][:] = 5.
    pair['valid'][9], pair['valid'][13] = parent_valid, trial_valid
    pair['penalty'][13] = child_penalty
    def admission():
        return solver.admit(current, archive, pair, np.array([0, 3]), candidates,
                            merits, used, np.random.default_rng(8), 7240.)
    if expected is None:
        with pytest.raises(ValueError, match='no finite post-birth'):
            admission()
    else:
        assert admission()['winners'][0] == expected

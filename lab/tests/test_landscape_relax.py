"""RELAX checks acceptance, evaluated-state provenance and full gradient replay."""
from types import SimpleNamespace
import json
import numpy as np
import pytest
from lab.landscape_search import relax, relax_state as rs
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import Recorder
from lab.public_reference.screen_audit import retain


def observed(value=1., feasible=True, penalty=0.):
    s = rs.state(np.zeros((16, 8)))
    s['valid'][:] = True
    s['loss'][:] = value
    s['feasible'][:] = feasible
    s['penalty'][:] = penalty
    return s


def test_acceptance_feasibility_and_temperature():
    p, t = observed(), observed(2.)
    out = rs.acceptance(p, t, np.zeros(8))
    assert out.tolist() == [False] * 4 + [True] * 4
    assert not rs.acceptance(p, observed(-100., False), np.zeros(8)).any()
    assert rs.acceptance(observed(0., False, 2.), observed(5., True), np.ones(8)).all()
    assert rs.acceptance(observed(0., False, 2.), observed(5., False, 1.), np.ones(8)).all()
    assert not rs.acceptance(observed(0., False, 1.), observed(-5., False, 2.), np.zeros(8)).any()
    assert rs.acceptance(p, observed(.9), np.ones(8)).all()


def test_transition_preserves_anchors_parent_and_resets_trial():
    current, parent, best = observed(), observed(.5), observed(1.)
    current['m'][:] = 2.
    current['v'][:] = 3.
    current['age'][:] = 44
    before = rs.copy(current)
    arrays = relax.transition(current, parent, best, np.random.default_rng(4), 2)
    for key in rs.FIELDS:
        np.testing.assert_array_equal(current[key][rs.ANCHORS], before[key][rs.ANCHORS])
    assert not arrays['accepted'][:4].any()
    assert np.all(current['age'][rs.WALKERS] == 0)
    assert np.all(current['m'][rs.WALKERS] == 0.)
    assert not current['valid'][rs.WALKERS].any()
    assert np.all(arrays['mask'].sum(axis=1) == 2)
    np.testing.assert_allclose(np.sqrt((arrays['noise'] ** 2).sum(axis=1) / 2), .4)
    assert np.all(parent['loss'][rs.WALKERS[:4]] == .5)


@pytest.mark.parametrize('dimension', [5, 9])
def test_sparse_proposal_uses_ceiling_of_quarter_dimension(dimension):
    parent = rs.state(np.zeros((16, dimension)))
    parent['valid'][:] = parent['feasible'][:] = True
    parent['loss'][:] = 1.
    parent['penalty'][:] = 0.
    result = relax.transition(rs.copy(parent), parent, rs.copy(parent), np.random.default_rng(4), 2)
    count = (dimension + 3) // 4
    assert np.all(result['mask'].sum(axis=1) == count)
    np.testing.assert_allclose(np.sqrt((result['noise'] ** 2).sum(axis=1) / count), .4)


class FakeEvaluator:
    def __init__(self, path, iterations, dt=1., partial=False):
        self.path, self.limit, self.dt = path, iterations, dt
        self.elapsed, self.count = 0., 0
        self.recorder = Recorder(path)
        self.partial = partial
        self.shards = []
    @property
    def exhausted(self):
        return self.count >= self.limit and not self.partial
    def record(self, event, **data):
        self.recorder.record(event, self.elapsed, **data)
    def retain(self, name, arrays):
        return retain(self.path / (name + '.npz'), arrays)
    def evaluate(self, points, gradients=False):
        assert gradients and points.shape == (16, 8)
        size = 4 if self.count >= self.limit else 16
        loss = np.square(points).sum(axis=1)
        grad = 2. * points
        for offset in range(0, size, 4):
            self.recorder.evaluation(points[offset:offset + 4], loss[offset:offset + 4],
                grad[offset:offset + 4], np.ones(4, bool), np.zeros(4),
                self.count * self.dt + self.dt * (offset + 4) / 16., 4, self.count + 1)
        if size != 16:
            raise BudgetDone()
        self.count += 1
        self.elapsed = self.count * self.dt + .0123  # Not the final logged batch time.
        return SimpleNamespace(loss=loss, grad=grad, feasible=np.ones(16, bool), penalty=np.zeros(16))
    def close(self):
        self.recorder.close()
        return dict(search_evidence=dict(evaluation_shards=self.recorder.shards),
                    assignment=dict(proposal_seed=17))


def exercise(path, iterations, dt=1., partial=False):
    evaluator = FakeEvaluator(path, iterations, dt, partial)
    starts = np.full((16, 8), .2)
    try:
        relax.run(evaluator, starts, None, None, np.random.default_rng(17))
    except BudgetDone:
        assert partial
    row = evaluator.close()
    row['selected_starts'] = retain(path / 'selected-starts.npz', dict(candidates=starts))
    report = relax.validate(path, row)
    events = [json.loads(x) for x in (path / 'events.jsonl').read_text().splitlines()]
    return report, events, row


def test_exact_512_updates_and_deterministic_replay(tmp_path):
    report, events, _ = exercise(tmp_path, 520)
    transitions = [e for e in events if e['event'] == 'relax_transition']
    assert report['iterations'] == 520 and report['transitions'] == 1
    assert transitions[0]['iteration'] == transitions[0]['block_steps'] == 512
    with np.load(tmp_path / 'relax-transition-1.npz') as s:
        assert s['best_age'][1] <= 511  # Best state was evaluated before update.
        assert np.all(s['after_age'][rs.WALKERS] == 0)


def test_freeze_restores_evaluated_archive_and_preserves_anchors(tmp_path):
    report, events, _ = exercise(tmp_path, 530, dt=14.)
    assert report['frozen'] and report['transitions'] == 1
    freeze = next(e for e in events if e['event'] == 'relax_freeze')
    assert freeze['update_seconds'] >= 7200
    assert all(e['update_seconds'] < 7200 for e in events if e['event'] == 'relax_transition')
    with np.load(tmp_path / 'relax-freeze.npz') as s:
        for key in rs.FIELDS:
            np.testing.assert_array_equal(s['after_' + key][rs.WALKERS], s['archive_' + key][rs.WALKERS])
            np.testing.assert_array_equal(s['after_' + key][rs.ANCHORS], s['before_' + key][rs.ANCHORS])


def test_partial_budget_wave_is_not_counted(tmp_path):
    report, events, _ = exercise(tmp_path, 3, partial=True)
    assert report['iterations'] == 3 and not report['transitions']
    assert events[-1]['partial_block_steps'] == 3


def test_replay_rejects_changed_update_clock(tmp_path):
    _, events, row = exercise(tmp_path, 3)
    next(e for e in events if e['event'] == 'relax_step')['update_seconds'] += 1.
    (tmp_path / 'events.jsonl').write_text('\n'.join(json.dumps(e) for e in events) + '\n')
    with pytest.raises(AssertionError):
        relax.validate(tmp_path, row)

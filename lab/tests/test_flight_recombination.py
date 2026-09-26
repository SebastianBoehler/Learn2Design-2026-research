"""Full-state inheritance, real relaxation decisions and terminal replay checks."""
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.flight_search import state as st, recombination as de
from lab.architecture_search.evaluation import BudgetDone
from lab.architecture_search.recording import Recorder
from lab.public_reference.screen_audit import retain


def result(x, loss=None, feasible=True, penalty=0.):
    n = len(x)
    return SimpleNamespace(loss=np.square(x).sum(axis=1) if loss is None else np.full(n, loss),
        grad=2*x, feasible=np.full(n, feasible), penalty=np.full(n, penalty))


def evaluated(x, loss=1., feasible=True, penalty=0.):
    s = st.state(x)
    st.observe(s, result(x, loss, feasible, penalty))
    return s


def test_archive_captures_evaluated_memory_not_later_update():
    s = evaluated(np.full((16, 7), .2))
    s['m'][:] = .13
    s['v'][:] = .09
    s['age'][:] = np.arange(7)
    archive = st.state(s['x'])
    st.improve(archive, s)
    expected = st.copy(s)
    st.update(s, np.ones_like(s['x']), 500., np.random.default_rng(4))
    assert not s['valid'].any()
    for key in st.FIELDS:
        np.testing.assert_array_equal(archive[key], expected[key])
    assert not np.array_equal(s['x'], archive['x'])


def test_coordinate_reset_preserves_unaffected_memory_and_scores():
    s = evaluated(np.ones((16, 4)))
    s['m'][:] = 3.; s['v'][:] = 4.; s['age'][:] = 7
    old = st.copy(s)
    mask = np.zeros_like(s['x'], bool); mask[2, 1] = True
    st.reset(s, np.zeros_like(s['x']), mask)
    for key in ('x', 'm', 'v', 'age'):
        np.testing.assert_array_equal(s[key][~mask], old[key][~mask])
        assert s[key][2, 1] == 0
    assert not s['valid'][2] and s['valid'].sum() == 15
    st.update(s, np.ones_like(s['x']), 100., np.random.default_rng(3))
    assert s['age'][2, 1] == 1 and s['age'][2, 0] == 8


def test_ordering_requires_finite_scores_and_physical_feasibility():
    x = np.zeros((16, 4))
    parent = evaluated(x, 0.)
    assert not st.better(evaluated(x, -10., False, 0.), parent).any()
    assert st.better(parent, evaluated(x, -10., False, 0.)).all()
    assert st.better(evaluated(x, 100., False, 1.), evaluated(x, 0., False, 2.)).all()
    assert not st.better(evaluated(x, -np.inf), parent).any()
    assert not st.better(evaluated(x, 0., False, np.nan), parent).any()


def test_mutation_distinct_donors_crossover_cap_and_memory_reset():
    parent = evaluated(np.arange(16*9).reshape(16, 9).astype(float))
    parent['age'][:] = 55; parent['m'][:] = 1.; parent['v'][:] = 2.
    child, arrays, factor = de.propose(parent, np.random.default_rng(5), 0)
    assert factor == .3 and arrays['mask'].any(axis=1).all()
    assert all(len(set(donors)) == 3 and i not in donors for i, donors in enumerate(arrays['donors']))
    assert (np.sqrt(np.mean(arrays['displacement']**2, axis=1)) <= 1.+1e-14).all()
    assert np.all(arrays['displacement'][~arrays['mask']] == 0)
    assert not child['valid'].any() and not child['age'].any() and not child['m'].any()
    assert de.propose(parent, np.random.default_rng(5), 1)[2] == .8


class Evaluator:
    def __init__(self, directory, limit, dt=1., partial=False, terminal_rows=4):
        self.directory, self.limit, self.dt, self.partial = directory, limit, dt, partial
        self.elapsed = 0.; self.calls = 0
        self.terminal_rows = terminal_rows
        self.cross_freeze_after_update = False
        self.recorder = Recorder(directory)
        self.snapshots = {}
    @property
    def exhausted(self):
        return self.elapsed >= 14400. or (self.calls >= self.limit and not self.partial)
    def record(self, event, **data):
        self.recorder.record(event, self.elapsed, **data)
        if self.cross_freeze_after_update and event == 'de_update':
            self.elapsed = 10800.
            self.cross_freeze_after_update = False
    def retain(self, name, arrays):
        assert name not in self.snapshots
        self.snapshots[name] = arrays
        return retain(self.directory / (name+'.npz'), arrays)
    def evaluate(self, points, gradients=False):
        assert self.elapsed < 14400. and gradients
        answer = result(points)
        count = self.terminal_rows if self.calls >= self.limit else 16
        for offset in range(0, count, 4):
            self.recorder.evaluation(points[offset:offset+4], answer.loss[offset:offset+4],
                answer.grad[offset:offset+4], answer.feasible[offset:offset+4],
                answer.penalty[offset:offset+4], self.elapsed+self.dt, 4, self.calls+1)
        self.elapsed += self.dt
        if count < 16:
            raise BudgetDone()
        self.calls += 1
        return answer


def exercise(directory, limit, dt=1., partial=False, terminal_rows=4, host_crossing=False):
    ev = Evaluator(directory, limit, dt, partial, terminal_rows)
    ev.cross_freeze_after_update = host_crossing
    starts = np.random.default_rng(2).normal(size=(16, 9))
    try:
        de.run(ev, starts, None, None, np.random.default_rng(17))
    except BudgetDone:
        assert partial
    ev.recorder.close()
    row = dict(assignment=dict(proposal_seed=17),
        search_evidence=dict(evaluation_shards=ev.recorder.shards),
        selected_starts=retain(directory/'selected-starts.npz', dict(candidates=starts)))
    events = [json.loads(line) for line in (directory/'events.jsonl').read_text().splitlines()]
    return ev, events, row


def test_child_gets_128_updates_then_evaluated_before_tournament(tmp_path):
    ev, events, row = exercise(tmp_path, 135)
    selected = next(e for e in events if e['event'] == 'de_select')
    assert selected['completed_updates'] == 128 and not selected['final']
    assert selected['seconds'] == 130  # Parent, child initial, 128 updated child states.
    saved = ev.snapshots['de-select-0']
    assert np.max(saved['best_age']) <= 128
    for slot in selected['selected']:
        for key in st.FIELDS:
            np.testing.assert_array_equal(saved['parent_'+key][slot], saved['best_'+key][slot])
    assert de.validate(tmp_path, row)['waves'] == 135


def test_freeze_stops_births_and_continues_saved_parent(tmp_path):
    ev, events, row = exercise(tmp_path, 20, dt=720.)
    selections = [e for e in events if e['event'] == 'de_select']
    assert len(selections) == 1 and selections[0]['final']
    assert selections[0]['seconds'] == 10800.
    assert all(e['seconds'] < 10800. for e in events if e['event'] == 'de_birth')
    assert any(e['final'] for e in events if e['event'] == 'de_update')
    assert not any(e['update_seconds'] >= 14400 for e in events if e['event'] == 'de_update')
    assert ev.calls == 20
    assert de.validate(tmp_path, row)['frozen']


@pytest.mark.parametrize('terminal_rows', [0, 4, 8, 12])
def test_terminal_request_after_last_update_replays(tmp_path, terminal_rows):
    ev, events, row = exercise(tmp_path, 4, partial=True, terminal_rows=terminal_rows)
    assert events[-1]['waves'] == 4
    assert events[-3]['event'] == 'de_update' and events[-3]['wave'] == 4
    assert events[-2]['event'] == 'de_poll'
    with np.load(tmp_path/'de-final.npz') as saved:
        assert not saved['current_valid'].any()  # Final update must not be skipped.
    recorded = 0
    for shard in row['search_evidence']['evaluation_shards']:
        with np.load(tmp_path/shard['file']) as data:
            recorded += len(data['loss'])
    assert recorded == 4*16 + terminal_rows
    assert de.validate(tmp_path, row)['waves'] == 4


def test_replay_rejects_clock_or_state_corruption(tmp_path):
    _, events, row = exercise(tmp_path, 4)
    next(e for e in events if e['event'] == 'de_evaluate')['update_seconds'] += .5
    (tmp_path/'events.jsonl').write_text('\n'.join(json.dumps(e) for e in events)+'\n')
    with pytest.raises((ValueError, AssertionError)):
        de.validate(tmp_path, row)


def test_expired_budget_never_calls_evaluator(tmp_path):
    ev = Evaluator(tmp_path, 1)
    ev.elapsed = 14400.
    de.run(ev, np.zeros((16, 5)), None, None, np.random.default_rng(3))
    ev.recorder.close()
    assert ev.calls == 0


def test_update_rejects_postdeadline_and_nonfinite_gradients():
    s = st.state(np.zeros((16, 3)))
    with pytest.raises(ValueError, match='clock'):
        st.update(s, np.ones((16, 3)), 14400., np.random.default_rng(0))
    with pytest.raises(ValueError, match='gradient'):
        st.update(s, np.full((16, 3), np.nan), 0., np.random.default_rng(0))


def test_replay_accounts_for_freeze_crossed_during_host_work(tmp_path):
    _, events, row = exercise(tmp_path, 5, host_crossing=True)
    selection = next(e for e in events if e['event'] == 'de_select')
    assert selection['final'] and selection['seconds'] == 10800.
    assert de.validate(tmp_path, row)['frozen']

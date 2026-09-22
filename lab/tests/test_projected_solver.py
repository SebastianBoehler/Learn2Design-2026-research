"""Projected geometry, secant/state invariants and actual adapter budget replay."""
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.projected_search import solver, state as ps
from lab.architecture_search.evaluation import Evaluator, BudgetDone


def result(x, target=.3, loss=None):
    u = ps.coordinates(x)
    g_u = 2. * (u-target)
    return SimpleNamespace(loss=np.sum((u-target)**2, axis=1) if loss is None else np.asarray(loss),
        grad=g_u*u*(1-u), feasible=np.ones(16, bool), penalty=np.zeros(16))


def test_sigmoid_chain_rule_recovers_known_physical_quadratic():
    # Expected derivative comes directly from f(u)=sum((u-.3)^2), independently
    # of the implementation's normalized-gradient calculation.
    u = np.tile([1e-9, .01, .2, .5, .9, 1.-1e-9], (16, 1))
    x = np.log(u)-np.log1p(-u)
    derivative_z = 2*(u-.3)*u*(1-u)
    actual_u, actual_g = ps.normalized_gradient(x, derivative_z)
    np.testing.assert_allclose(actual_u, u, rtol=1e-15, atol=1e-16)
    np.testing.assert_allclose(actual_g, 2*(u-.3), rtol=2e-7, atol=1e-15)
    # An independent central difference well away from boundaries.
    middle = u[:, 2:5]
    h = 1e-6
    numerical = ((middle+h-.3)**2-(middle-h-.3)**2)/(2*h)
    np.testing.assert_allclose(actual_g[:, 2:5], numerical, rtol=1e-9, atol=1e-10)


def test_first_scale_projection_cap_and_exact_initial_zero_gradient():
    x = np.zeros((16, 3)); s = ps.state(x, 0.)
    trial, u, g, d = ps.propose(s, result(x))
    np.testing.assert_allclose(np.max(np.abs(d), axis=1), .02)
    assert np.max(np.abs(d)) <= ps.CAP
    extreme = np.full((16, 3), -30.)
    s = ps.state(extreme, 0.)
    r = result(extreme, target=-1.)
    trial, _, _, d = ps.propose(s, r)
    assert np.all(ps.coordinates(trial) >= ps.EPS*(1-1e-14))
    assert np.max(np.abs(d)) <= ps.CAP+1e-14
    s = ps.state(extreme, 0.); r.grad[:] = 0.
    trial, _, _, d = ps.propose(s, r)
    np.testing.assert_array_equal(trial, extreme)
    np.testing.assert_array_equal(d, 0.)


@pytest.mark.parametrize('change,expected', [(0., 1.), (-1., 1.),
                                           (.2, .5), (1e8, ps.ALPHA_MIN), (1e-8, ps.ALPHA_MAX)])
def test_bb_sign_and_clamps(change, expected):
    s = ps.state(np.zeros((16, 3)), 0.)
    s['initialized'][:] = True; s['pending'][:] = True
    s['previous_u'][:] = .4
    r = result(s['x'])
    _, g = ps.normalized_gradient(s['x'], r.grad)
    s['previous_g'][:] = g-change
    ps.propose(s, r)
    np.testing.assert_allclose(s['alpha'], expected)
    assert not s['pending'].any()


def test_rejection_retains_coordinates_and_halving_survives_next_wave():
    s = ps.state(np.zeros((16, 3)), 0.)
    r = result(s['x']); trial, u, g, d = ps.propose(s, r)
    old = ps.copy(s)
    rejected = result(trial, loss=np.full(16, 100.))
    assert not ps.admit(s, trial, u, g, d, rejected).any()
    np.testing.assert_array_equal(s['x'], old['x'])
    np.testing.assert_array_equal(s['alpha'], old['alpha']/2)
    ps.propose(s, r)
    np.testing.assert_array_equal(s['alpha'], old['alpha']/2)
    accepted = result(trial)
    assert ps.admit(s, trial, u, g, d, accepted).all()
    np.testing.assert_array_equal(s['previous_u'], u)
    np.testing.assert_array_equal(s['previous_g'], g)
    assert s['pending'].all()


def test_nonmonotone_history_uses_last_eight_accepted_total_losses():
    s = ps.state(np.zeros((16, 3)), 0.)
    for i in range(10): ps.remember(s, np.full(16, float(i)), np.ones(16, bool))
    assert np.all(s['history_count'] == 8)
    assert set(s['history'][0]) == set(range(2, 10))
    u = ps.coordinates(s['x']); g = np.zeros_like(u); d = np.zeros_like(u)
    assert ps.admit(s, s['x'].copy(), u, g, d, result(s['x'], loss=np.full(16, 8.5))).all()
    assert not ps.admit(s, s['x'].copy(), u, g, d, result(s['x'], loss=np.full(16, 10.))).any()


def test_feasibility_archive_and_restart_survivors_and_no_reuse():
    starts = np.zeros((16, 3)); candidates = np.arange(120.).reshape(40, 3)/100
    candidates[:16] = starts; merits = np.arange(40., dtype=float)
    used = ps.initial_usage(starts, candidates, merits)
    s = ps.state(starts, 0.)
    r = result(starts); ps.observe(s, r)
    r.loss[:] = -100; r.feasible[:] = False; r.penalty[:] = 0
    ps.observe(s, r)
    assert s['best_feasible'].all() and np.all(s['best_loss'] > -100)
    s['best_loss'] = np.arange(16., dtype=float)
    s['alpha'][:] = .7; s['history'][:] = 2.; s['pending'][:] = True
    before = ps.copy(s)
    assert ps.restart(s, candidates, merits, used, 3599.) is None
    evidence = ps.restart(s, candidates, merits, used, 3600.)
    slots = evidence['slots']; np.testing.assert_array_equal(slots, [15, 14, 13, 12])
    np.testing.assert_array_equal(evidence['candidate_indices'], [16, 17, 18, 19])
    for key in s: np.testing.assert_array_equal(s[key][:12], before[key][:12])
    assert not s['pending'][slots].any() and not s['initialized'][slots].any()
    assert np.all(s['birth'][slots] == 3600.)
    second = ps.restart(s, candidates, merits, used, 5400.)
    assert not set(second['slots']) & set(slots)
    np.testing.assert_array_equal(second['candidate_indices'], [20, 21, 22, 23])


@pytest.mark.parametrize('bad', ['gradient', 'jacobian', 'overflow'])
def test_invalid_numerical_geometry_fails_explicitly(bad):
    x = np.zeros((16, 3)); g = np.ones_like(x)
    if bad == 'gradient': g[0, 0] = np.nan
    elif bad == 'jacobian': x[:] = 1000.
    else: x[:] = -30.; g[:] = np.finfo(float).max
    with pytest.raises((ValueError, FloatingPointError)):
        ps.normalized_gradient(x, g)


class Objective:
    def __init__(self, calls, dt=1.):
        self.limit, self.dt = calls, dt
        self.calls = self.eval_count = 0
        self.time_steps = []
    @property
    def time_elapsed(self): return self.calls*self.dt
    @property
    def budget_exceeded(self): return self.calls >= self.limit
    def evaluate(self, points):
        self.calls += 1; self.eval_count += len(points)
        self.time_steps.append(self.time_elapsed)
        u = ps.coordinates(points); g = 2*(u-.3)*u*(1-u)
        return np.sum((u-.3)**2, axis=1), g, dict(is_feasible=np.ones(len(points), bool), penalty=np.zeros(len(points)))
    def vmap_value_and_grad_aux(self, points):
        assert points.shape == (4, 3)
        return self.evaluate(points)
    def vmap_value_aux(self, points):
        assert points.shape == (8, 3)
        loss, _, aux = self.evaluate(points)
        return loss, aux


def recorded(path, calls, dt=1.):
    obj = Objective(calls, dt); evaluator = Evaluator(obj, path)
    starts = np.random.default_rng(3).normal(size=(16, 3))
    candidates = np.concatenate((starts, np.random.default_rng(4).normal(size=(48, 3))))
    merits = np.arange(64., dtype=float)
    try: solver.run(evaluator, starts, candidates, merits, None)
    except BudgetDone: assert obj.budget_exceeded
    evidence = evaluator.close()
    np.savez(path/'selected-starts.npz', candidates=starts)
    np.savez(path/'initial-screen.npz', candidates=candidates, merits=merits)
    row = dict(search_evidence=evidence, selected_starts=dict(file='selected-starts.npz'),
               initial_screen=dict(file='initial-screen.npz'))
    return obj, row


@pytest.mark.parametrize('calls', [0, 1, 3, 4, 5, 6, 7, 10, 11, 12, 13])
def test_actual_adapter_partial_gradient_and_value_budget_replay(tmp_path, calls):
    obj, row = recorded(tmp_path, calls)
    report = solver.validate(tmp_path, row)
    assert obj.calls == calls
    assert report['completed_waves'] == calls//6
    assert report['gradient_waves'] == calls//6 + int(calls % 6 >= 4)
    assert row['search_evidence']['padding_evaluations'] == 0


def test_all_restart_times_and_full_state_replay(tmp_path):
    _, row = recorded(tmp_path, 72, dt=180.)
    report = solver.validate(tmp_path, row)
    assert report['restarts'] == 5
    events = [json.loads(line) for line in (tmp_path/'events.jsonl').read_text().splitlines()]
    restarts = [e for e in events if e['event'] == 'projected_restart']
    assert [e['scheduled_seconds'] for e in restarts] == list(ps.EVENTS)
    for e in restarts:
        with np.load(tmp_path/e['retained']['file']) as saved:
            slots = saved['slots']
            assert np.all(e['update_seconds']-saved['before_birth'][slots] >= ps.LIFETIME)


@pytest.mark.parametrize('change', ['gradient', 'value_points', 'clock', 'state', 'starts'])
def test_exact_replay_rejects_tampering(tmp_path, change):
    _, row = recorded(tmp_path, 12)
    if change == 'clock':
        path = tmp_path/'events.jsonl'
        events = [json.loads(line) for line in path.read_text().splitlines()]
        next(e for e in events if e['event'] == 'projected_gradient')['update_seconds'] = -1.
        path.write_text(''.join(json.dumps(e)+'\n' for e in events))
    else:
        path, field = ((tmp_path/'projected-final.npz', 'current_alpha') if change == 'state' else
            (tmp_path/'selected-starts.npz', 'candidates') if change == 'starts' else
            (tmp_path/row['search_evidence']['evaluation_shards'][0]['file'],
             'points' if change == 'value_points' else 'grad'))
        with np.load(path) as saved: arrays = {k: saved[k].copy() for k in saved.files}
        offset = 16 if change == 'value_points' else 0
        if arrays[field].ndim == 2: arrays[field][offset, 0] += .3
        else: arrays[field][0] += .3
        np.savez(path, **arrays)
    with pytest.raises((AssertionError, ValueError)):
        solver.validate(tmp_path, row)


def test_rejected_initial_step_below_bb_floor_never_increases():
    s = ps.state(np.full((16, 3), -25.), 0.)
    r = result(s['x']); r.grad[:] = 1.
    trial, u, g, d = ps.propose(s, r)
    initial = s['alpha'].copy()
    assert np.all(initial < ps.ALPHA_MIN)
    rejected = result(trial, loss=np.full(16, 100.))
    ps.admit(s, trial, u, g, d, rejected)
    np.testing.assert_array_equal(s['alpha'], initial/2)
    floor = s['rejection_floor'].copy()
    for _ in range(100): ps.admit(s, trial, u, g, d, rejected)
    np.testing.assert_array_equal(s['alpha'], floor)
    assert np.all(s['alpha'] <= initial)


def test_exact_clock_after_retention_overhead_preserves_initial_birth(tmp_path):
    class TimedObjective(Objective):
        overhead = 123.
        @property
        def time_elapsed(self): return self.calls*self.dt+self.overhead
    obj = TimedObjective(12)
    class TimedEvaluator(Evaluator):
        def retain(self, *args):
            value = super().retain(*args)
            obj.overhead += .125
            return value
        def record(self, *args, **kwargs):
            super().record(*args, **kwargs)
            obj.overhead += .03125
    evaluator = TimedEvaluator(obj, tmp_path)
    starts = np.full((16, 3), .2)
    candidates = np.concatenate((starts, np.ones((20, 3))))
    merits = np.arange(len(candidates), dtype=float)
    solver.run(evaluator, starts, candidates, merits, None)
    row = dict(search_evidence=evaluator.close(), selected_starts=dict(file='selected-starts.npz'),
        initial_screen=dict(file='initial-screen.npz'))
    np.savez(tmp_path/'selected-starts.npz', candidates=starts)
    np.savez(tmp_path/'initial-screen.npz', candidates=candidates, merits=merits)
    assert solver.validate(tmp_path, row)['completed_waves'] == 2
    first = json.loads((tmp_path/'events.jsonl').read_text().splitlines()[0])
    assert first['seconds'] > first['local_started_seconds'] == 123.


def test_restart_event_consumed_once_when_lifetime_guard_denies(monkeypatch, tmp_path):
    monkeypatch.setattr(ps, 'LIFETIME', 100000.)
    _, row = recorded(tmp_path, 72, dt=180.)
    assert solver.validate(tmp_path, row)['restarts'] == 0
    events = [json.loads(line) for line in (tmp_path/'events.jsonl').read_text().splitlines()]
    skips = [e for e in events if e['event'] == 'projected_restart_skipped']
    assert len(skips) == 5 and events[-1]['events_processed'] == 5

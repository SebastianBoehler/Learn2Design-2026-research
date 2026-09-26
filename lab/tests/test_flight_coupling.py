"""Continuation coordinate mechanics; no simulator or instance scoring."""
from types import SimpleNamespace
import numpy as np
import pytest
from scipy.special import expit
from lab.flight_search import coupling as c, state as fs


def test_public_roles_single_tied_and_no_reflectivity():
    pairs = [('m', 'reflectivity'), [['a', 'length'], ['b', 'length']],
             [('m2', 'reflectivity'), ('m3', 'reflectivity')], ('s', 'angle')]
    np.testing.assert_array_equal(c.reflectivity_mask(pairs, 4), [1, 0, 1, 0])
    assert not c.reflectivity_mask([('x', 'tuning')], 1).any()
    for invalid in [[['m']], [[['a', 'length'], ['b', 'reflectivity']]], [('a', 2)]]:
        with pytest.raises(ValueError):
            c.reflectivity_mask(invalid, 1)
    with pytest.raises(ValueError, match='dimension'):
        c.reflectivity_mask(pairs, 3)


@pytest.mark.parametrize('seconds,expected', [(0,.1),(1799.9,.1),(1800,.1),
    (2099.99,.1),(2100,.1*17/18),(3600,.1*2/3),(7199,.1/18),(7200,0),(14400,0)])
def test_schedule_absolute_scored_boundaries(seconds, expected):
    assert c.interval(seconds) == pytest.approx(expected)


@pytest.mark.parametrize('a', [0., .1, .003])
def test_chain_rule_by_finite_difference(a):
    rng = np.random.default_rng(9)
    x = rng.normal(size=(3, 5)) * 2
    mask = np.array([1,0,1,0,1], dtype=bool)
    native, jac = c.native_points(x, mask, a)
    gradient = 2 * native * jac
    h = 1e-6
    for row in range(3):
        for col in range(5):
            plus, minus = x.copy(), x.copy()
            plus[row,col] += h
            minus[row,col] -= h
            fplus = np.sum(c.native_points(plus,mask,a)[0] ** 2)
            fminus = np.sum(c.native_points(minus,mask,a)[0] ** 2)
            assert gradient[row,col] == pytest.approx((fplus-fminus)/(2*h), rel=2e-6,abs=2e-7)
    np.testing.assert_array_equal(native[:,~mask], x[:,~mask])
    np.testing.assert_array_equal(jac[:,~mask], 1)


def test_widen_preserves_points_and_selectively_resets_memory():
    mask = np.array([0,1,0], bool)
    s = fs.state(np.tile([1.,-2.,3.], (16,1)))
    s['m'][:], s['v'][:], s['age'][:] = .2, .3, 17
    s['valid'][:] = True
    before = fs.copy(s)
    native = c.native_points(s['x'],mask,.1)[0]
    assert c.widen(s,mask,.1,.05)
    np.testing.assert_allclose(c.native_points(s['x'],mask,.05)[0],native,atol=1e-14)
    for key in ['x','m','v','age']:
        np.testing.assert_array_equal(s[key][:,~mask],before[key][:,~mask])
    for key in ['m','v','age']:
        np.testing.assert_array_equal(s[key][:,mask],0)
    assert not s['valid'].any()
    assert c.widen(s,mask,.05,0)
    np.testing.assert_allclose(s['x'],native,atol=1e-14)
    with pytest.raises(ValueError,match='widen'):
        c.widen(s,mask,0,.1)


def test_initial_clipping_saturation_identity_and_zero_roles():
    x = np.tile([-1000.,1000.,7.],(16,1))
    mask = np.array([1,1,0],bool)
    y = c.initial_coordinates(x,mask,.1)
    native,jac = c.native_points(y,mask,.1)
    assert np.isfinite(y).all() and np.isfinite(jac).all()
    assert np.all(expit(native[:,mask]) > .1)
    assert np.all(expit(native[:,mask]) < .9)
    np.testing.assert_array_equal(native[:,~mask],x[:,~mask])
    np.testing.assert_array_equal(c.native_points(x,mask,0)[0],x)
    no = np.zeros(3,bool)
    s = fs.state(x)
    s['valid'][:] = True
    before = fs.copy(s)
    assert not c.widen(s,no,.1,0)
    for key in s:
        np.testing.assert_array_equal(s[key],before[key])


class Evaluator:
    def __init__(self, reflectivity=True):
        self.obj = SimpleNamespace(bounds=np.array([[0.,0.],[1.,1.]]),
            optimization_pairs=[('m','reflectivity' if reflectivity else 'tuning'),('l','power')])
        self.elapsed = 1750.
        self.events, self.arrays, self.seen = [], {}, []
    @property
    def exhausted(self):
        return len(self.seen) == 5
    def retain(self,name,arrays):
        self.arrays[name] = {k:v.copy() for k,v in arrays.items()}
        return {'file':name+'.npz'}
    def record(self,event,**data):
        self.events.append(dict(event=event,**data))
    def evaluate(self,points,gradients=False):
        assert gradients
        self.seen.append(points.copy())
        self.elapsed += 1400.
        return SimpleNamespace(loss=np.sum(points**2,axis=1),grad=2*points,
            penalty=np.zeros(16),feasible=np.ones(16,bool))


@pytest.mark.parametrize('roles', [True,False])
def test_full_policy_records_matched_archive_and_opens_bounds(roles):
    e = Evaluator(roles)
    c.run(e,np.ones((16,2)),None,None,np.random.default_rng(9))
    finish = e.events[-1]
    assert finish['waves'] == 5 and finish['a'] == 0
    for event in e.events:
        if event['event'] == 'coupling_transition':
            assert event['normalized_continuity_error'] < 1e-14
            assert event['reset_coordinates'] == int(roles)
    for arrays in e.arrays.values():
        mask = arrays['reflectivity_mask']
        for i in range(16):
            if arrays['archive_valid'][i]:
                native = c.native_points(arrays['archive_x'][i:i+1],mask,arrays['archive_a'][i])[0][0]
                np.testing.assert_allclose(native,arrays['archive_native'][i],atol=1e-14)
                assert arrays['archive_loss'][i] == pytest.approx(np.sum(native**2))
    assert e.arrays['coupling-final']['current_valid'].all()


class PublicObjective:
    bounds = np.array([[0.,0.],[1.,1.]])
    optimization_pairs = [('m','reflectivity'),('l','power')]
    def __init__(self,calls):
        self.limit = calls
        self.calls = self.eval_count = 0
        self.time_steps = []
    @property
    def time_elapsed(self):
        return 130. + self.calls * 400.
    @property
    def budget_exceeded(self):
        return self.calls >= self.limit
    def vmap_value_and_grad_aux(self,points):
        self.calls += 1
        self.eval_count += 4
        self.time_steps.append(self.time_elapsed)
        return (np.sum(points**2,axis=1),2*points,
                dict(is_feasible=np.ones(4,bool),penalty=np.zeros(4)))


def make_recording(directory,calls):
    from lab.architecture_search.evaluation import Evaluator as ActualEvaluator, BudgetDone
    obj = PublicObjective(calls)
    evaluator = ActualEvaluator(obj,directory)
    starts = np.ones((16,2))
    try:
        c.run(evaluator,starts,None,None,np.random.default_rng(37))
    except BudgetDone:
        assert obj.budget_exceeded
    evidence = evaluator.close()
    np.savez(directory/'selected-starts.npz',candidates=starts)
    return dict(search_evidence=evidence,assignment=dict(proposal_seed=37),
                selected_starts=dict(file='selected-starts.npz'))


@pytest.mark.parametrize('calls',[0,1,4,5,17,21,24,36])
def test_recorded_full_replay_and_partial_budget(tmp_path,calls):
    row = make_recording(tmp_path,calls)
    report = c.validate(tmp_path,row)
    assert report['waves'] == calls//4
    if calls >= 24:
        assert report['final_a'] == 0
    assert row['search_evidence']['actual_evaluations'] == calls*4


@pytest.mark.parametrize('tamper',['seed','mapping','gradient'])
def test_replay_rejects_tampered_evidence(tmp_path,tamper):
    row = make_recording(tmp_path,24)
    if tamper == 'seed':
        row['assignment']['proposal_seed'] += 1
    else:
        filename,key = ('coupling-transition-1.npz','current_a') if tamper == 'mapping' else (
            row['search_evidence']['evaluation_shards'][0]['file'],'grad')
        path = tmp_path/filename
        with np.load(path) as saved:
            arrays = {k:saved[k].copy() for k in saved.files}
        arrays[key].flat[0] += .001
        np.savez(path,**arrays)
    with pytest.raises((ValueError,AssertionError)):
        c.validate(tmp_path,row)

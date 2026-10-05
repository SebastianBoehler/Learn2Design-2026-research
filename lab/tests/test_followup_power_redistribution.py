"""Mechanism checks for the future-only measured power intervention."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import numpy as np
import pytest

from lab.followup_wave.power_audit import rounded_logit_point, verify
from lab.followup_wave.power_operator import TIMES, CAP, direction
from lab.followup_wave.power_profiles import PowerProfiles
from lab.followup_wave.power_redistribution import ORIGINAL_SHA, source_text

ROOT = Path(__file__).resolve().parents[2]


def test_native_source_fingerprint_and_patch_compile():
    source = (ROOT/'run_data/exp092/reference/rank4_compatible.py').read_text()
    assert hashlib.sha256(source.encode()).hexdigest() == ORIGINAL_SHA
    changed = source_text(source)
    compile(changed, 'power-profile', 'exec')
    assert changed.count('self._power.before(') == 1
    assert changed.count('self._power.memory(') == 1
    assert changed.count('self._power.native_reset(') == 2
    with pytest.raises(ValueError, match='source differs'):
        source_text(source+'\n# changed')


def test_local_power_direction_respects_every_group_constraint():
    unit = np.array([.50, .50])
    low, high = unit-.001, unit+.001
    sensitivity = np.array([1., 1.001, .999, 1.0005, .9995])
    utility = np.array([[.99, .8], [.989, .8], [.991, .8], [.99, .799], [.99, .801]])
    delta, gradient, jacobian, reason = direction(sensitivity, utility, unit, low, high)
    assert reason == 'trial'
    assert np.max(np.abs(delta)) <= .02+1e-12
    assert np.all(utility[0]+jacobian@delta <= 1+1e-10)
    assert gradient@delta < 0


def test_replayed_logit_allows_two_ulps_only_on_power_coordinate():
    expected = np.array([.25, -.7880416922627191])
    actual = expected.copy()
    actual[1] = np.nextafter(expected[1], -np.inf)
    actual[1] = np.nextafter(actual[1], -np.inf)
    rounded_logit_point(actual, expected, [1])
    actual[1] = np.nextafter(actual[1], -np.inf)
    with pytest.raises(ValueError, match='trial point differs'):
        rounded_logit_point(actual, expected, [1])
    actual = expected.copy()
    actual[0] = np.nextafter(expected[0], np.inf)
    with pytest.raises(ValueError, match='trial nonpower point differs'):
        rounded_logit_point(actual, expected, [1])


def test_insert_preserves_parent_and_native_age_semantics(tmp_path, monkeypatch):
    row = {}
    profile = PowerProfiles(tmp_path, row)
    profile.ctx = {'power': [0], 'pairs': [[['boundary01', 'power']]]*3}
    profile.age = np.full((16, 3), 100, np.int64)
    x = np.zeros((16, 3)); m = np.ones((16, 3)); v = np.ones((16, 3))*2
    best_x, best_merit = x.copy(), np.arange(16, dtype=float)
    parent = dict(slot=0, x=x[0].copy(), m=m[0].copy(), v=v[0].copy(),
        age=profile.age[0].copy(), loss=.5, sensitivity=.5,
        utilization=np.array([.95]), step=100, seconds=1700.)
    profile.archives[0] = parent
    profile.current_merit = np.arange(16, dtype=float)
    child_x = parent['x'].copy(); child_x[0] = .1
    monkeypatch.setattr(profile, 'stage', lambda obj, p, episode, started:
                        dict(x=child_x.copy(), loss=.4, parent=p, stage=0))
    obj = SimpleNamespace(time_elapsed=1800.1, budget_exceeded=False)
    xx, mm, vv, bx, bm = profile.before(obj, x, m, v, best_x, best_merit, 101)
    xx, mm, vv = map(np.asarray, (xx, mm, vv))
    assert np.array_equal(xx[0], x[0]) and np.array_equal(mm[0], m[0])
    assert np.array_equal(vv[0], v[0]) and profile.archives[0] is parent
    assert xx[15, 0] == .1 and np.all(xx[15, 1:] == x[0, 1:])
    assert mm[15, 0] == vv[15, 0] == profile.age[15, 0] == 0
    assert np.array_equal(mm[15, 1:], m[0, 1:])
    assert np.array_equal(profile.age[15, 1:], parent['age'][1:])
    assert bx[15, 0] == .1 and bm[15] == .4
    profile.native_reset('selection', np.array([15]), 4000, all_memory=True)
    assert np.all(profile.age == 4000)
    import jax.numpy as jnp
    profile.memory(jnp.asarray(mm), jnp.asarray(vv), jnp.ones_like(mm), 4001, .9, .999)
    assert np.all(profile.age == 4001)


def test_partial_horizon_does_not_admit_second_model_batch(tmp_path):
    profile = PowerProfiles(tmp_path, {})
    profile.ctx = {'thresholds': {k: 1. for k in ('hard', 'soft', 'detector')}}

    class Objective:
        time_elapsed = 1800.
        eval_count = 0
        time_steps = []
        budget_exceeded = False

        def vmap_value_aux(self, x):
            self.eval_count += len(x)
            self.time_elapsed = 2400.
            self.time_steps.append(self.time_elapsed)
            self.budget_exceeded = True
            values = np.ones(len(x))
            powers = {k: np.full((len(x), 1, 1), .5) for k in ('hard', 'soft', 'detector')}
            return values, dict(is_feasible=np.ones(len(x), bool), penalty=np.zeros(len(x)),
                                sensitivity_loss=values, power_values=powers)

    obj = Objective()
    result = profile._score(obj, np.zeros((11, 3)), started=1800.)
    assert result['x'].shape == (8, 3)
    assert obj.eval_count == 8
    assert result['requested'].tolist() == [8]


def test_scored_model_accepts_only_actual_feasible_power_gain(tmp_path):
    profile = PowerProfiles(tmp_path, {})
    profile.ctx = dict(power=[0], thresholds={k: 1. for k in ('hard', 'soft', 'detector')})
    parent = dict(slot=0, x=np.zeros(3), m=np.ones(3), v=np.ones(3),
                  age=np.ones(3, int), loss=.5, sensitivity=.5,
                  utilization=np.array([.5/.55, .2, .2]), step=10, seconds=1799.)

    class Objective:
        time_elapsed = 1800.
        eval_count = 0
        time_steps = []
        budget_exceeded = False

        def vmap_value_aux(self, x):
            from scipy.special import expit
            self.eval_count += len(x)
            self.time_elapsed += 1.
            self.time_steps.append(self.time_elapsed)
            unit = expit(x[:, 0]); sensitivity = 1.-unit
            feasible = unit <= .55
            powers = dict(hard=(unit/.55)[:, None, None],
                          soft=np.full((len(x), 1, 1), .2),
                          detector=np.full((len(x), 1, 1), .2))
            return sensitivity, dict(is_feasible=feasible,
                penalty=np.zeros(len(x)), sensitivity_loss=sensitivity, power_values=powers)

    obj = Objective()
    child = profile.stage(obj, parent, episode=0, started=1800.)
    assert child is not None and child['loss'] < parent['loss']
    assert obj.eval_count == 16  # one padded model batch, one scored trial batch
    assert profile.audit['stages'][0]['accepted']
    assert profile.audit['stages'][0]['actual_gain'] > 0
    with np.load(tmp_path/'power-stage-00.npz') as data:
        assert data['model_requested'].tolist() == [3]
        assert data['trial_feasible'][0]
        assert data['trial_utilization'][0, 0] < 1


def test_scored_model_without_gain_has_serializable_audit(tmp_path):
    profile = PowerProfiles(tmp_path, {})
    profile.ctx = dict(power=[0], thresholds={k: 1. for k in ('hard', 'soft', 'detector')})
    parent = dict(slot=0, x=np.zeros(3), m=np.ones(3), v=np.ones(3),
                  age=np.ones(3, int), loss=.5, sensitivity=.5,
                  utilization=np.array([.5, .2, .2]), step=10, seconds=1799.)

    class Objective:
        time_elapsed = 1800.
        eval_count = 0
        time_steps = []
        budget_exceeded = False

        def vmap_value_aux(self, x):
            self.eval_count += len(x)
            self.time_elapsed += 1.
            self.time_steps.append(self.time_elapsed)
            values = np.full(len(x), .5)
            powers = {k: np.full((len(x), 1, 1), .2)
                      for k in ('hard', 'soft', 'detector')}
            return values, dict(is_feasible=np.ones(len(x), bool),
                penalty=np.zeros(len(x)), sensitivity_loss=values, power_values=powers)

    assert profile.stage(Objective(), parent, episode=0, started=1800.) is None
    stage = profile.audit['stages'][0]
    assert stage['reason'] == 'no_predicted_gain'
    assert stage['predicted_gain'] is None
    json.dumps(profile.audit, allow_nan=False)


def test_pilot_requires_a_scored_model_stage(tmp_path):
    receipt_path = tmp_path/'starts.npz'
    np.savez_compressed(receipt_path, candidates=np.zeros((16, 3)))
    receipt = dict(file=receipt_path.name,
                   sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest())
    (tmp_path/'curve.json').write_text(json.dumps([]))
    row = dict(algorithm_source=dict(original_sha256=ORIGINAL_SHA,
        method='POWER_REDISTRIBUTION'), assignment=dict(topology_seed=425),
        selected_starts=receipt, power_redistribution=dict(schedule=list(TIMES),
        cap_seconds=CAP, context=dict(power=[0, 1, 2, 3, 4], pairs=[None]*3),
        episodes=[{}], stages=[]))
    with pytest.raises(ValueError, match='pilot never scored a power model'):
        verify(row, tmp_path, pilot=True)

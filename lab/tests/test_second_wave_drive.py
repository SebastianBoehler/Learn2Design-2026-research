"""DRIVE public-role and native-hook mechanics; no simulator scoring."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from scipy.special import expit
from lab.second_wave import drive
from lab.second_wave.drive_roles import roles, candidates, winner
from lab.second_wave.drive_profiles import Profiles, CAP


def context():
    return SimpleNamespace(bounds=np.array([[0., 0., -360., 0.], [200., 10., 360., 1.]]),
        optimization_pairs=[('boundary01', 'power'), ('boundary10', 'db'),
                            ('boundary10', 'angle'), ('m11', 'reflectivity')],
        problem_spec={'params': {'size': 1, 'topology': 'A-LSSH'}})


class AnalyticClock:
    """Deterministic test double exercising accounting without real evaluations."""
    def __init__(self, seconds=899., duration=2., ceiling=14400.):
        self.__dict__.update(vars(context()))
        self.time_elapsed, self.duration, self.ceiling = seconds, duration, ceiling
        self.eval_count = 0
        self.time_steps, self.loss_history, self.is_feasible_history = [], [], []

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.ceiling

    def vmap_value_aux(self, points):
        assert not self.budget_exceeded
        self.time_elapsed += self.duration
        self.eval_count += len(points)
        unit = expit(points)
        losses = ((unit-np.array([.25, .1, .5, .5]))**2).sum(axis=1)
        feasible = unit[:, 0] <= .8
        self.time_steps.append(self.time_elapsed)
        self.loss_history.append(losses.copy()); self.is_feasible_history.append(feasible.copy())
        return losses, {'is_feasible': feasible, 'penalty': np.where(feasible, 0., 1.)}

    def curve(self):
        return [dict(seconds=t, losses=l.tolist(), feasible=f.tolist()) for t, l, f in
                zip(self.time_steps, self.loss_history, self.is_feasible_history)]


def test_actual_426_public_roles_without_scoring():
    from lab.parallel_context import prepare
    import jax
    previous = jax.config.jax_enable_x64
    jax.config.update("jax_enable_x64", True)
    try:
        obj, _, _ = prepare(426, 200108, 201108, 14400)
        value = roles(obj)
        assert obj.eval_count == 0
        assert value['power'] and value['squeezers']
        for group in value['squeezers']:
            assert set(group) == {'components', 'db', 'angle'}
    finally:
        jax.config.update("jax_enable_x64", previous)


def test_role_mapping_ties_absence_and_rejection():
    obj = context()
    obj.optimization_pairs[0] = [('boundary01', 'power'), ('boundary21', 'power')]
    obj.problem_spec['params']['topology'] = 'A-LSSL'
    assert roles(obj)['power'] == [0]
    obj.optimization_pairs[0][1] = ('boundary21lo', 'power')
    with pytest.raises(ValueError, match='boundary type'):
        roles(obj)
    obj = context()
    obj.optimization_pairs[1] = [('boundary10', 'db'), ('boundary12', 'db')]
    with pytest.raises(ValueError, match='ties must match'):
        roles(obj)
    obj = context()
    obj.optimization_pairs = [('m'+str(i), 'tuning') for i in range(4)]
    assert roles(obj)['power'] == [] and roles(obj)['squeezers'] == []
    obj.optimization_pairs[0] = [('m', 'tuning'), ('n', 'power')]
    with pytest.raises(ValueError, match='mixed-property'):
        roles(obj)


def test_physical_power_multipliers_and_preserved_other_logits():
    public = roles(context())
    x = np.array([0., .17, -.8, 30.])
    proposed = candidates(x, public, 'power', 0)
    np.testing.assert_allclose(expit(proposed[:, 0])*200, [100, 50, 75, 125, 150])
    np.testing.assert_array_equal(proposed[:, 1:], np.broadcast_to(x[1:], (5, 3)))
    x[0] = 20.
    proposed = candidates(x, public, 'power', 0)
    assert len(proposed) == 3  # current is exact; illegal upward multipliers are rejected
    assert np.all(expit(proposed[:, 0])*200 <= 200)


def test_squeezing_grid_honors_narrow_bounds_and_unmodified_coordinates():
    obj = context(); obj.bounds[:, 1] = [2., 7.]; obj.bounds[:, 2] = [-35., 25.]
    public = roles(obj); x = np.array([.17, 0., 0., -.25])
    proposed = candidates(x, public, 'squeeze', 0)
    physical = obj.bounds[0]+np.diff(obj.bounds, axis=0)[0]*expit(proposed)
    assert np.all(physical >= obj.bounds[0]) and np.all(physical <= obj.bounds[1])
    np.testing.assert_array_equal(proposed[:, [0, 3]], np.broadcast_to(x[[0, 3]], (len(proposed), 2)))
    assert physical[:, 1].min() == pytest.approx(2., abs=1e-10)
    assert physical[:, 1].max() == pytest.approx(7., abs=1e-10)
    assert physical[:, 2].max() < 25. or physical[:, 2].max() == pytest.approx(25.)


@pytest.mark.parametrize('loss,flags,selected', [([2, 1], [1, 1], 1), ([2, 1], [1, 0], 0),
    ([1, 1], [1, 1], 0), ([np.nan, 3], [1, 1], 1), ([0, 1], [0, 1], 1),
    ([np.nan, -1], [0, 0], 0)])
def test_accepts_only_actual_feasible_strict_improvement(loss, flags, selected):
    assert winner(np.asarray(loss), flags) == selected


def test_episode_boundaries_and_selective_state_reset(tmp_path):
    obj = AnalyticClock(); row = {}; p = Profiles(tmp_path, row); p.initialize(obj)
    x = np.zeros((16, 4)); m = np.ones_like(x); v = np.full_like(x, 2.)
    p.started(obj, x)
    unchanged = p.before(obj, x, m, v, 12)
    assert unchanged[0] is x and not row['drive']['episodes']
    obj.time_elapsed = 900.
    y, first, second = map(np.asarray, p.before(obj, x, m, v, 12))
    changed = y != x
    assert changed[8:10].any() and not changed[:8].any() and not changed[10:].any()
    np.testing.assert_array_equal(first[~changed], m[~changed])
    np.testing.assert_array_equal(second[~changed], v[~changed])
    assert np.all(first[changed] == 0) and np.all(second[changed] == 0)
    assert np.all(p.offset[changed] == 12) and np.all(p.offset[~changed] == 0)
    assert obj.eval_count > 0 and row['drive']['spent_seconds'] > 0
    p.reset([8], 13)
    assert not p.offset[8].any()
    assert p.offset[9].any()


def test_admission_cap_stops_new_calls_including_mid_profile(tmp_path):
    obj = AnalyticClock(seconds=900., duration=20.); row = {}
    p = Profiles(tmp_path, row); p.initialize(obj); p.spent = CAP-1.
    x = np.zeros((16, 4))
    p.before(obj, x, x, x, 20)
    assert obj.eval_count == 8  # one admitted batch can finish after the cap
    assert len(row['drive']['stages']) == 1
    assert row['drive']['spent_seconds'] == CAP+19


def test_pilot_audit_and_tampered_acceptance(tmp_path):
    obj = AnalyticClock(); row = {'algorithm_source': dict(original_sha256=drive.ORIGINAL_SHA,
        profile_coordinate_reset=True)}
    p = Profiles(tmp_path, row); p.initialize(obj)
    x = np.zeros((16, 4)); m = np.ones_like(x); v = m.copy(); p.started(obj, x)
    for number, seconds in enumerate((900., 1800.)):
        obj.time_elapsed = seconds
        x, m, v = p.before(obj, x, m, v, 10+number)
        values = [obj.vmap_value_aux(np.asarray(x)[start:start+8]) for start in (0, 8)]
        p.evaluated(obj, x, m, v, 11+number, np.concatenate([item[0] for item in values]),
            np.zeros((16, 4)), np.concatenate([item[1]['is_feasible'] for item in values]), np.zeros(16))
    (tmp_path/'curve.json').write_text(json.dumps(obj.curve()))
    checked = drive.verify(row, tmp_path, pilot=True)
    assert checked['passed'] and checked['episodes'] == 2 and checked['accepted'] > 0
    row['drive']['stages'][0]['accepted'] = not row['drive']['stages'][0]['accepted']
    with pytest.raises(ValueError, match='acceptance differs'):
        drive.verify(row, tmp_path, pilot=True)


def test_fingerprinted_native_hooks_build_without_scoring(tmp_path):
    source = Path('run_data/exp092/reference/rank4_compatible.py')
    row = {}; alg = drive.build(source, tmp_path, row, 201108)
    assert alg.inner.chunk_size == 8 and alg.inner.screen_chunk == 32
    assert alg.inner.noise0 == 0 and alg.inner.n_chains == 16
    assert alg.module and row['drive']['initializer'] == 'native16'
    text = drive.source_text(source.read_text())
    assert text.count('self._drive.before(obj, X, m, v, step)') == 1
    assert text.count('self._drive.reset(') == 2
    with pytest.raises(ValueError, match='fingerprint'):
        drive.source_text(source.read_text()+'\n')

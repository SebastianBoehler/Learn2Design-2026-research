"""R mechanics using synthetic arrays/clock only; never score a real Objective."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from scipy.special import expit
from lab.next_wave import routing
from lab.next_wave.routing_operator import context, proposals, choose, powers, read, CAP
from lab.next_wave.routing_state import Routing

ASSET = Path(__file__).resolve().parents[2]/'run_data/exp092/reference/rank4_compatible.py'


def metadata():
    return SimpleNamespace(bounds=np.array([[1e-12, -360., 0.], [1-1e-12, 360., 200.]]),
        optimization_pairs=[(('m1', 'reflectivity'), ('m2', 'reflectivity')),
                            ('s1', 'angle'), ('laser', 'power')],
        power_thresholds=dict(hard=3500000., soft=2000., detector=.01))


class Clock:
    """Synthetic differentiable toy, not dfbench or the physical simulator."""
    def __init__(self, seconds=0., ceiling=14400., duration=20.):
        self.__dict__.update(vars(metadata()))
        self.time_elapsed, self.ceiling, self.duration = seconds, ceiling, duration
        self.time_steps, self.loss_history, self.is_feasible_history = [], [], []
        self.eval_count, self.max_time, self.n_params = 0, 14400., 3
        self.problem_spec = dict(params=dict(topology='toy'))
        self.calls = []

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= self.ceiling

    @property
    def budget_progress_fraction(self):
        return min(self.time_elapsed/14400., 1.)

    def set_space_mode(self, *args, **kwargs):
        pass

    def warmup_vmap_value_aux(self, **kwargs):
        pass

    warmup_vmap_value_and_grad_aux = warmup_vmap_value_aux

    def start_logging(self):
        assert self.eval_count == 0

    def evaluate(self, x):
        assert not self.budget_exceeded
        x = np.asarray(x)
        self.time_elapsed += self.duration
        self.eval_count += len(x)
        # Routing is initially neutral, so genuine acceptable children exist.
        loss = .0001*(expit(x[:, 0])-.5)**2 + .01*(x[:, 1]**2+x[:, 2]**2)
        feasible = np.ones(len(x), bool)
        aux = dict(is_feasible=feasible, penalty=np.zeros(len(x)), sensitivity_loss=loss,
            violations=np.zeros((len(x), 3)), power_values={k: np.full((len(x), 1), v*.5)
                                                        for k, v in self.power_thresholds.items()})
        self.time_steps.append(self.time_elapsed)
        self.loss_history.append(loss); self.is_feasible_history.append(feasible)
        self.calls.append(x.copy())
        grad = np.column_stack((np.zeros(len(x)), .02*x[:, 1], .02*x[:, 2]))
        return loss, grad, aux

    def vmap_value_aux(self, x):
        loss, _, aux = self.evaluate(x)
        return loss, aux

    def vmap_value_and_grad_aux(self, x):
        return self.evaluate(x)

    def curve(self):
        return [dict(seconds=t, losses=l.tolist(), feasible=f.tolist()) for t, l, f in
                zip(self.time_steps, self.loss_history, self.is_feasible_history)]


def test_roles_ties_no_reflectivity_and_mixed_rejection():
    obj = metadata()
    assert context(obj)['reflectivity'] == [0]
    obj.optimization_pairs[0] = ('m1', 'tuning')
    assert context(obj)['reflectivity'] == []
    obj.optimization_pairs[0] = [('m1', 'tuning'), ('m2', 'reflectivity')]
    with pytest.raises(ValueError, match='mixed-property'):
        context(obj)


def test_public_425_context_zero_evaluations():
    from lab.parallel_context import prepare
    import jax
    before = jax.config.jax_enable_x64
    jax.config.update('jax_enable_x64', True)
    try:
        obj, _, _ = prepare(425, 200107, 201107, 14400)
        ctx = context(obj)
        assert len(ctx['reflectivity']) > 8
        assert obj.eval_count == 0
    finally:
        jax.config.update('jax_enable_x64', before)


def test_proposal_only_changes_reflectivity_and_clips_interior():
    ctx = context(metadata())
    parent = np.array([0., 2., -3.])
    points = proposals(parent, ctx, 0)
    np.testing.assert_array_equal(points[:, 1:], np.repeat(parent[None, 1:], 3, axis=0))
    np.testing.assert_allclose(expit(points[1:, 0]), [1e-4, 1-1e-4])
    assert len(proposals(np.array([-10., 2., -3.]), ctx, 0)) == 1


def test_rotation_and_eight_coordinate_limit():
    ctx = dict(reflectivity=list(range(20)))
    a, b = proposals(np.zeros(20), ctx, 0), proposals(np.zeros(20), ctx, 1)
    assert a.shape == b.shape == (17, 20)
    assert set(np.where(a[1:] != 0)[1]) == set(range(8))
    assert set(np.where(b[1:] != 0)[1]) == set(range(8, 16))


def test_acceptance_loss_headroom_feasibility_and_padding():
    ctx = context(metadata()); x = proposals(np.zeros(3), ctx, 0)
    loss, flags, utilization = np.array([1., 1.001, .999]), np.ones(3, bool), np.array([.5, .505, .52])
    assert choose(x, loss, flags, utilization, np.ones(3, bool), ctx) == 1
    assert choose(x, loss, flags, utilization, [True, False, True], ctx) == 0
    assert choose(x, loss, [True, False, True], utilization, [True]*3, ctx) == 0
    assert choose(x, loss+np.array([0., .002, 0.]), flags, utilization, [True]*3, ctx) == 0


def test_invalid_power_rejects_candidate_without_crashing():
    ctx = context(metadata())
    _, ratio = powers({'power_values': dict(hard=np.array([[1.], [np.nan]]),
        soft=np.zeros((2, 0)), detector=np.zeros((2, 0)))}, ctx['thresholds'], 2)
    assert np.isfinite(ratio[0]) and ratio[1] == np.inf


def test_freeze_pauses_x_moments_age_and_release_resets_only_mask(tmp_path):
    obj = Clock(seconds=2000.)
    row = {}; r = Routing(tmp_path, row); r.initialize(obj)
    x, m, v = [np.full((16, 3), value) for value in (2., .1, .2)]
    r.age[:] = 30; r.until[4, 0] = 2100.; r.protect[4] = 2400.
    r.age[4, 0] = 0; m[4, 0] = v[4, 0] = 0
    r.frozen = r.until > obj.time_elapsed
    mm, vv, _, _ = r.memory(obj, m, v, np.ones_like(x), 31, .9, .99)
    update = r.mask_update(obj, x, mm, vv, np.ones_like(x), 31)
    assert update[4, 0] == mm[4, 0] == vv[4, 0] == r.age[4, 0] == 0
    assert r.age[4, 1] == 31
    r.next_episode = 4
    obj.time_elapsed = 2100.
    xx, mm, vv, _, _ = r.before(obj, x, mm, vv, x.copy(), np.zeros(16), 31)
    np.testing.assert_array_equal(xx, x)
    assert not r.frozen.any() and r.age[4, 0] == 0
    assert r.eligible(np.array([3, 4, 5]), 2399.).tolist() == [3, 5]
    assert r.eligible(np.array([4]), 2400.).tolist() == [4]
    with pytest.raises(ValueError, match='protected'):
        r.reset('kick', [4], 31, 2399.)


@pytest.mark.parametrize('pilot', [True, False])
def test_compiled_native_run_and_validator(tmp_path, pilot):
    import jax
    before = jax.config.jax_enable_x64
    jax.config.update('jax_enable_x64', True)
    try:
        row = {}; alg = routing.build(ASSET, tmp_path, row, 2)
        obj = Clock(ceiling=2400. if pilot else 14400.)
        alg.inner.prepare = lambda *a, **kw: None
        alg.inner._load_index = lambda objective: None
        alg.inner._build_starts = lambda *a, **kw: np.repeat(np.array([[.5, .1, 100.1]]), 16, axis=0)
        alg.optimize(obj, random_seed=3)
        (tmp_path/'curve.json').write_text(json.dumps(obj.curve()))
        result = routing.verify(row, tmp_path, pilot)
        assert result['accepted'] > 0 and result['passed']
        assert len(row['routing']['episodes']) == (1 if pilot else 4)
        assert obj.time_elapsed >= obj.ceiling
        # Alter a source-level schedule invariant; the validator must reject it.
        row['routing']['schedule'][0] = 1.
        with pytest.raises(ValueError, match='schedule'):
            routing.verify(row, tmp_path, pilot)
    finally:
        jax.config.update('jax_enable_x64', before)


def test_fingerprint_rejects_source_drift():
    with pytest.raises(ValueError, match='fingerprint'):
        routing.source_text(ASSET.read_text()+'\n')


def test_cap_admits_one_call_overrun_then_stops(tmp_path):
    from lab.next_wave.routing_profiles import stage
    obj = Clock(seconds=1800., duration=20.)
    row = {}; r = Routing(tmp_path, row); r.initialize(obj)
    r.spent = CAP-1
    parent = dict(x=np.zeros(3), m=np.ones(3), v=np.ones(3), age=np.ones(3, int),
                  loss=0., lineage=1, step=1, seconds=1700., call_index=0)
    child = stage(r, obj, parent, 0, 1, 1800.)
    assert child is not None and obj.eval_count == 8
    assert row['routing']['stages'][0]['cap_overrun_seconds'] == 19.
    assert stage(r, obj, parent, 0, 1, 1800.) is None
    assert obj.eval_count == 8


def test_archives_are_evaluated_before_update_and_resets_clear_lineage(tmp_path):
    obj = Clock(seconds=10.)
    r = Routing(tmp_path, {}); r.initialize(obj)
    x, m, v = [np.full((16, 3), n) for n in (2., .2, .4)]
    r.age[:] = 7; r.last_times = np.full(16, 10.); r.last_indices = np.tile(np.arange(8), 2)
    r.evaluated(obj, x, m, v, 8, np.arange(16.), np.ones(16, bool), np.zeros(16))
    x[:] = 999; m[:] = 999
    np.testing.assert_array_equal(r.archives[0]['x'], [2.]*3)
    np.testing.assert_array_equal(r.archives[0]['m'], [.2]*3)
    old = r.lineage[0]
    r.reset('kick', [0], 8, 10.)
    assert r.archives[0] is None and r.lineage[0] != old
    assert (r.age[0] == 8).all()


def test_pre_episode_native_trajectory_is_unchanged(tmp_path):
    import jax
    from types import ModuleType
    previous = jax.config.jax_enable_x64
    jax.config.update('jax_enable_x64', True)
    try:
        wrapped = routing.build(ASSET, tmp_path, {}, 2)
        module = ModuleType('native_test_only'); module.__file__ = str(ASSET)
        exec(compile(ASSET.read_text(), str(ASSET), 'exec'), module.__dict__)
        native = module.ParallelAdamSubmission()
        for inner in (native, wrapped.inner):
            inner.prepare = lambda *a, **kw: None
            inner._load_index = lambda objective: None
            inner._build_starts = lambda *a, **kw: np.repeat(np.array([[.5, .1, 100.1]]), 16, axis=0)
        reference, candidate = Clock(ceiling=1600.), Clock(ceiling=1600.)
        native.optimize(reference, random_seed=3)
        wrapped.optimize(candidate, random_seed=3)
        assert len(reference.calls) == len(candidate.calls)
        for left, right in zip(reference.calls, candidate.calls, strict=True):
            np.testing.assert_array_equal(left, right)
    finally:
        jax.config.update('jax_enable_x64', previous)

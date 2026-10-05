"""Child state, clock placement, native replacement hooks and charged allowance."""
from types import ModuleType, SimpleNamespace
import numpy as np
import pytest
from lab.public_reference.identity import ASSETS
from lab.reset_age.mixed import MixedCorrectionAge, load
from lab.sunday_power.patch import source_text
from lab.sunday_power.policy import Policy
from lab.sunday_power.state import correction_exponents, install_child


@pytest.mark.parametrize('slot', [2, 3, 10, 11])
def test_child_resets_destination_without_inheriting_parent_clock_or_moments(slot):
    x = np.arange(48, dtype=float).reshape(16, 3)
    m, v, bx = x+100, x+200, x+300
    bm, age = np.arange(16, dtype=float), np.arange(16)+20
    parent = slot//8*8
    child = dict(x=x[parent]+.125, loss=-1., parent=dict(slot=parent))
    after = install_child(x, m, v, bx, bm, age, child, slot, [slot])
    keep = np.arange(16) != slot
    for name, before in zip(('x', 'm', 'v', 'best_x', 'best_merit', 'age'), (x, m, v, bx, bm, age)):
        np.testing.assert_array_equal(after[name][keep], before[keep])
    np.testing.assert_array_equal(after['m'][slot], 0)
    np.testing.assert_array_equal(after['v'][slot], 0)
    assert after['age'][slot] == 0
    assert correction_exponents(after['age'], 100)[slot] == (1 if slot % 2 == 0 else 101)
    assert after['best_merit'][slot] == -1
    np.testing.assert_array_equal(x, np.arange(48).reshape(16, 3))


def test_selection_keeps_better_destination_archive():
    x = np.zeros((16, 3))
    bm = np.full(16, -2.)
    after = install_child(x, x, x, x+4, bm, np.zeros(16),
                          dict(x=np.ones(3), loss=-1., parent=dict(slot=0)), 1, [1])
    np.testing.assert_array_equal(after['best_x'][1], 4)
    assert after['best_merit'][1] == -2.


@pytest.mark.parametrize('slot,due,parent', [(1, [], 0), (1, [0, 1], 0), (9, [9], 0)])
def test_admission_rejects_live_parent_replacement_wrong_deme_or_unscheduled_slot(slot, due, parent):
    x = np.zeros((16, 3))
    with pytest.raises(ValueError, match='not eligible'):
        install_child(x, x, x, x, np.ones(16), np.ones(16),
                      dict(x=np.ones(3), loss=0., parent=dict(slot=parent)), slot, due)


def test_actual_submitted_patch_has_identical_updates_and_native_opportunities_without_child():
    import jax.numpy as jnp
    original = (ASSETS/'rank4_compatible.py').read_text()
    candidate = ModuleType('test_sunday_source')
    candidate.__file__ = str(ASSETS/'rank4_compatible.py')
    exec(compile(source_text(original), candidate.__file__, 'exec'), candidate.__dict__)

    class Objective:
        n_params, max_time = 3, 14400
        bounds = (np.zeros(3), np.ones(3))
        def __init__(self): self.steps = 0
        def set_space_mode(self, *a, **k): pass
        def set_seed(self, *a): pass
        def warmup_vmap_value_and_grad_aux(self, **k): pass
        def warmup_vmap_value_aux(self, **k): pass
        def start_logging(self): pass
        @property
        def budget_exceeded(self): return self.steps >= 5
        @property
        def budget_progress_fraction(self): return [.01, .32, .5, .8, .9][self.steps-1] if self.steps else 0
        @property
        def time_elapsed(self): return self.budget_progress_fraction*14400

    traces, events, ages = [], [], []
    for module in (load(ASSETS/'rank4_compatible.py'), candidate):
        alg = module.ParallelAdamSubmission(n_transplant=0, screen_pool=0, kick_mode='elite')
        alg._build_starts = lambda *a, **k: np.full((16, 3), .5)
        trace, opportunities = [], []
        def gradients(obj, x, *a):
            trace.append(np.asarray(x).copy()); obj.steps += 1
            return jnp.arange(16.)+1, jnp.ones_like(x), jnp.ones(16, bool), jnp.zeros(16)
        def replace(kind, obj, x, m, v, bx, bm, clock, due, step, progress):
            opportunities.append((kind, step, list(due)))
            return x, m, v
        alg._sunday = SimpleNamespace(started=lambda *a: None, evaluated=lambda *a: None, replace=replace)
        alg._chunked_vg_aux = gradients
        alg.optimize(Objective(), random_seed=7)
        traces.append(trace); events.append(opportunities); ages.append(alg.correction_age.ages.copy())
    np.testing.assert_array_equal(traces[0], traces[1])
    np.testing.assert_array_equal(ages[0], ages[1])
    assert any(kind == 'selection' for kind, _, _ in events[1])
    assert any(kind == 'kick' for kind, _, _ in events[1])


def test_probe_charges_storage_and_refuses_child_after_allowance(tmp_path):
    row = {}
    policy = Policy(tmp_path, row, 'A')
    obj = SimpleNamespace(time_elapsed=300., budget_exceeded=False)
    parent = dict(slot=0, x=np.zeros(3), loss=2.)
    def stage(obj, parent, remaining):
        assert remaining == 100.
        obj.time_elapsed += 101.
        return dict(x=np.ones(3), loss=1.), {}, dict(accepted=True, ready=True)
    policy.operator = SimpleNamespace(stage=stage)
    assert policy.probe(obj, parent) is None
    assert policy.spent == 101.
    assert row['bounded_intervention']['cap_overrun_seconds'] == 1.
    assert not row['bounded_intervention']['probes'][0]['ready']
    assert policy.probe(obj, parent) is None


def test_policy_only_uses_due_slot_in_parent_deme_and_preserves_mixed_age(tmp_path):
    policy = Policy(tmp_path, {}, 'A')
    parent = dict(slot=0, x=np.zeros(3), loss=2., utilization=np.array([.99]))
    policy.archives[0] = parent
    obj = SimpleNamespace(time_elapsed=1000., budget_exceeded=False)
    def stage(*args):
        obj.time_elapsed += 1.
        return dict(x=np.ones(3), loss=1.), {}, dict(accepted=True, ready=True)
    policy.operator = SimpleNamespace(stage=stage)
    clock = MixedCorrectionAge(16, 'mixed')
    clock.advance(1); clock.clear('kick', [3], 1, .1)
    x = np.zeros((16, 3)); bx = x.copy(); bm = np.full(16, np.inf)
    out = policy.replace('kick', obj, x, x, x, bx, bm, clock, [3], 1, .1)
    np.testing.assert_array_equal(np.asarray(out[0])[3], 1.)
    assert len(policy.audit['admissions']) == 1
    np.testing.assert_array_equal(clock.advance(2).ravel(), correction_exponents(np.array([1,1,1,0]+[1]*12), 1))

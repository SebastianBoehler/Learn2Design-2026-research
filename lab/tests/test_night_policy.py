"""Native trajectory, archive isolation and timing-conservation regression tests."""
from types import ModuleType, SimpleNamespace
import numpy as np
import pytest
from lab.public_reference.identity import ASSETS
from lab.reset_age.mixed import load, MixedCorrectionAge
from lab.night_refine.algorithm import source_text, build
from lab.night_refine.policy import Policy
from lab.fresh_panel_fu.state_io import load_record


def test_observation_patch_preserves_native_updates_selection_and_restart():
    import jax.numpy as jnp
    original = (ASSETS/'rank4_compatible.py').read_text()
    patched = ModuleType('night_native_test')
    patched.__file__ = str(ASSETS/'rank4_compatible.py')
    exec(compile(source_text(original), patched.__file__, 'exec'), patched.__dict__)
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
    traces, ages = [], []
    for module in (load(ASSETS/'rank4_compatible.py'), patched):
        alg = module.ParallelAdamSubmission(n_transplant=0, screen_pool=0, kick_mode='elite')
        alg._build_starts = lambda *a, **k: np.full((16, 3), .5)
        trace = []
        def gradients(obj, x, *args):
            trace.append(np.asarray(x).copy()); obj.steps += 1
            return jnp.arange(16.)+1, jnp.ones_like(x), jnp.ones(16, bool), jnp.zeros(16)
        alg._chunked_vg_aux = gradients
        alg._sunday = SimpleNamespace(started=lambda *a: None, evaluated=lambda *a: None)
        alg.optimize(Objective(), random_seed=7)
        traces.append(trace); ages.append(alg.correction_age.ages.copy())
    np.testing.assert_array_equal(traces[0], traces[1])
    np.testing.assert_array_equal(ages[0], ages[1])
    assert '.replace(' not in source_text(original).split('self._sunday')[1]


@pytest.mark.parametrize('elapsed', [2., 101.])
def test_probe_keeps_all_native_state_and_uses_separate_outer_clock(tmp_path, elapsed):
    policy = Policy(tmp_path, {}, 'P')
    obj = SimpleNamespace(time_elapsed=3600., budget_exceeded=False)
    parent = dict(x=np.zeros(3), loss=2., utilization=np.array([.99]))
    policy.global_archive = parent
    state = dict(x=np.zeros((16, 3)), m=np.ones((16, 3)), v=np.ones((16, 3)),
                 age=np.arange(16), best_x=np.zeros((16, 3)), best_merit=np.ones(16))
    def stage(obj, parent, remaining):
        obj.time_elapsed += elapsed
        return dict(x=np.ones(3), loss=1.), {}, dict(accepted=True, ready=True, inner_started=3600.001)
    policy.operator = SimpleNamespace(stage=stage)
    policy.probe(obj, parent, {k:v.copy() for k,v in state.items()}, state, 3600., 3600.)
    probe = policy.audit['probes'][0]
    assert policy.spent == elapsed and probe['outer_started'] == 3600.
    assert probe['branch_accepted'] == (elapsed <= 100)
    arrays = load_record(tmp_path, probe['state'])
    for key in state:
        np.testing.assert_array_equal(arrays[key+'_before'], arrays[key+'_after'])


def test_build_enforces_complete_S_and_has_no_live_replacement_hooks(tmp_path):
    for method in ('S', 'P', 'Q'):
        row = {}
        alg = build(ASSETS/'rank4_compatible.py', tmp_path, row, 1, method)
        assert alg.inner.n_chains == 16 and alg.inner.select_fracs == (.5, .8)
        assert row['independent_refinement']['method'] == method
    assert '._sunday.replace(' not in source_text((ASSETS/'rank4_compatible.py').read_text())

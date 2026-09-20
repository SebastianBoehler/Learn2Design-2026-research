"""Exercise compiled native control flow across the synthetic evaluator boundary."""
import jax.numpy as jnp
import numpy as np
import pytest
from lab.public_reference.identity import ASSETS
from lab.reset_age.patch import load


class SyntheticContext:
    def __init__(self):
        self.started, self.steps, self.n_params = False, 0, 3
        self.bounds = (np.zeros(3), np.ones(3))
        self.max_time = 14400

    def set_space_mode(self, *args, **kwargs): pass
    def set_seed(self, *args): pass

    def warmup_vmap_value_and_grad_aux(self, **kwargs):
        assert not self.started

    def start_logging(self):
        assert not self.started
        self.started = True

    @property
    def budget_exceeded(self): return self.steps >= 5

    @property
    def budget_progress_fraction(self):
        return [.01, .32, .5, .8, .9][self.steps-1] if self.steps else 0

    @property
    def time_elapsed(self): return self.budget_progress_fraction * 14400


@pytest.mark.parametrize('enabled', [False, True, 'mixed'])
def test_actual_patch_runs_kicks_selection_and_overlapping_clears(enabled):
    if enabled == 'mixed':
        from lab.reset_age.mixed import load as load_mixed
        module = load_mixed(ASSETS/'rank4_compatible.py')
    else:
        module = load(ASSETS/'rank4_compatible.py', enabled)
    algorithm = module.ParallelAdamSubmission(n_transplant=0, screen_pool=0, kick_mode='elite')
    algorithm._build_starts = lambda *args, **kwargs: np.full((16,3), .5)
    context = SyntheticContext()

    def gradient(obj, parameters, *args, **kwargs):
        assert obj.started
        obj.steps += 1
        return (jnp.arange(16,dtype=float)+1, jnp.ones_like(parameters),
                jnp.ones(16,dtype=bool), jnp.zeros(16))

    algorithm._chunked_vg_aux = gradient
    algorithm.optimize(context, random_seed=7)
    events = algorithm.correction_age.events
    selections = [e for e in events if e['kind']=='selection']
    kicks = [e for e in events if e['kind']=='kick']
    assert [e['slots'] for e in selections] == [list(range(16))]*2
    assert len(kicks) >= 2
    overlapping = [e for e in kicks if e['step']==selections[0]['step']]
    assert overlapping and all(e['ages_before']==[0]*len(e['slots']) for e in overlapping)
    assert algorithm.correction_age.global_step == 5


@pytest.mark.parametrize('successful_injections', [0, 1, 3])
def test_actual_kick_clear_uses_requested_mask_even_when_donors_run_out(successful_injections):
    import ast
    from types import SimpleNamespace
    from lab.reset_age.patch import source_text
    from lab.reset_age.state import CorrectionAge
    source=source_text((ASSETS/'rank4_compatible.py').read_text(),True)
    nodes=[]
    for node in ast.walk(ast.parse(source)):
        text=ast.get_source_segment(source,node) or ''
        if (isinstance(node,ast.Assign) and text.startswith(('m = jnp.where(jnp.isin','v = jnp.where(jnp.isin'))
                or isinstance(node,ast.Expr) and text.startswith('self.correction_age.clear("kick"')):
            nodes.append(node)
    assert len(nodes)==3
    age=CorrectionAge(16,True)
    for step in range(1,11):age.advance(step)
    scope=dict(jnp=jnp,np=np,B=16,kick_idx=np.array([8,9,10]),m=jnp.ones((16,3)),
               v=jnp.ones((16,3)),n_new=successful_injections,step=10,prog=.32,
               self=SimpleNamespace(correction_age=age))
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<native-kick-mask>','exec'),scope)
    expected=np.ones((16,3));expected[[8,9,10]]=0
    np.testing.assert_array_equal(scope['m'],expected)
    np.testing.assert_array_equal(scope['v'],expected)
    assert age.ages.tolist()==[10]*8+[0]*3+[10]*5


def test_actual_nonfinite_rescue_does_not_reset_moment_age():
    class EarlyContext(SyntheticContext):
        @property
        def budget_progress_fraction(self):return self.steps*.01
    module=load(ASSETS/'rank4_compatible.py',True)
    algorithm=module.ParallelAdamSubmission(n_transplant=0,screen_pool=0,kick_mode='elite')
    algorithm._build_starts=lambda *a,**k:np.full((16,3),.5)
    context=EarlyContext()
    def gradient(obj,parameters,*a,**k):
        obj.steps+=1
        losses=jnp.ones(16).at[0].set(jnp.nan if obj.steps==2 else 1.)
        grads=jnp.ones_like(parameters).at[0].set(jnp.nan)
        return losses,grads,jnp.ones(16,dtype=bool),jnp.zeros(16)
    algorithm._chunked_vg_aux=gradient
    algorithm.optimize(context,random_seed=7)
    assert algorithm.correction_age.events==[]
    assert algorithm.correction_age.ages.tolist()==[5]*16

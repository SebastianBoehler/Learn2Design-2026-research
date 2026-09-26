"""Joint donor identity, protection and actual-gradient replay regressions."""
from pathlib import Path
import numpy as np
import pytest
from lab.flight_search import donor_prior as prior, joint
from lab.architecture_search.evaluation import Evaluator, BudgetDone
from lab.public_reference.screen_audit import retain

ROOT = Path(__file__).resolve().parents[2]


def bank():
    entries = np.array([(b'a',.1),(b'b',.2),(b'c',.3),(b'd',.4),(b'e',.5)],
                      dtype=[('unique_hash','S24'),('loss','f8')])
    return dict(values=np.array([[.1,.9],[.9,.1],[.5,.5],[.6,.6],[.2,.8]]),
        mask=np.ones((5,2),bool),roles=[(('a','x'),),(('b','y'),)],entries=entries,
        rows=np.arange(5),topology=np.array(['AB-X']*4+['AC-X']),hashes={'test':'fixture'})


def proposals(seed=12, excluded=()):
    return prior.generate(bank(),'AA-X',np.array([[0,0],[1,1]]),
                          [('a','x'),('b','y')],seed,excluded)


def test_joint_draws_keep_actual_row_correlations_and_group_weights():
    x,a,r=proposals()
    assert x.shape==(1024,2) and r['groups']==2
    assert set(a['source_rows'][:768])=={0,1,4}
    for i,row in enumerate(a['source_rows'][:768]):
        np.testing.assert_array_equal(a['unit_before_jitter'][i],bank()['values'][row])
    np.testing.assert_array_equal(a['group_weights'],[.5,.5])
    np.testing.assert_array_equal(a['jitter'][768:],0)
    assert not r['canonical_graph_equivalence_verified']
    np.testing.assert_array_equal(x,proposals()[0])


def test_excluded_families_and_exact_target_fail_closed():
    _,a,r=proposals(excluded=['AB-X'])
    assert set(a['source_groups'][:768])=={'AC-X'}
    with pytest.raises(ValueError,match='no eligible'):
        proposals(excluded=['AB-X','AC-X'])
    b=bank();b['topology'][0]='AA-X'
    with pytest.raises(ValueError,match='overlaps'):
        prior.generate(b,'AA-X',np.array([[0,0],[1,1]]),[('a','x'),('b','y')],1)


def test_coupled_roles_are_not_scalar_property_aliases():
    assert prior.key_role("['a', 'length']|['b', 'length']")==(('a','length'),('b','length'))
    assert prior.key_role("'a'|'length'")==(('a','length'),)
    with pytest.raises(ValueError):prior.key_role('unsafe|name')


def test_missing_roles_are_explicit_uniform_draws():
    x,a,_=prior.generate(bank(),'AA-X',np.array([[0,0],[1,1]]),[('a','x'),('c','z')],12)
    assert not a['matched'][:,1].any()
    assert a['matched'][:768,0].all()
    assert len(np.unique(a['unit_before_jitter'][:768,1]))==768


def test_selection_protects_eight_best_and_eight_distinct_starts():
    x,_,_=proposals();merit=np.linspace(0,1,1024)
    selected=joint.select(x,merit)
    np.testing.assert_array_equal(selected[:8],np.arange(8))
    assert len(set(selected))==16 and np.all(selected[8:]<136)
    limited=merit.copy();limited[20:]=np.inf
    assert np.all(joint.select(x,limited)<20)
    with pytest.raises(ValueError,match='finite screen'):
        joint.select(x,np.full(1024,np.inf))


def test_quiet_adam_has_native_nominal_clock_without_noise_or_reset():
    x=np.zeros((16,2));m=x.copy();v=x.copy();g=np.ones_like(x)
    y,m,v,age=joint.update(x,m,v,0,g,600.)
    expected=-(.2-.18*600/14400)/(1+1e-8)
    np.testing.assert_allclose(y,expected,rtol=1e-13)
    assert age==1
    _,_,_,age=joint.update(y,m,v,age,g,601.)
    assert age==2
    with pytest.raises(ValueError,match='gradient'):
        joint.update(x,m,v,1,np.full_like(x,np.nan),600.)


class AnalyticObjective:
    """Local deterministic calculus fixture, never a simulator or real task."""
    eval_count=0
    time_elapsed=100.
    def __init__(self):self.time_steps=[]
    @property
    def budget_exceeded(self):return self.time_elapsed>=110.
    def vmap_value_and_grad_aux(self,x):
        self.time_elapsed+=1.;self.eval_count+=len(x);self.time_steps.append(self.time_elapsed)
        return np.sum(x*x,axis=1),2*x,dict(is_feasible=np.ones(len(x),bool),penalty=np.zeros(len(x)))


def test_every_quiet_update_replays_and_retains_partial_final_batch(tmp_path):
    candidates,arrays,audit=proposals()
    losses=np.sum(candidates*candidates,axis=1);feasible=np.ones(1024,bool);penalties=np.zeros(1024)
    chosen=joint.select(candidates,losses);starts=candidates[chosen]
    row=dict(joint_prior=audit)
    retain(tmp_path/'joint-proposals.npz',arrays)
    retain(tmp_path/'initial-screen.npz',dict(candidates=candidates,losses=losses,
        feasible=feasible,penalties=penalties,merits=losses,selected=chosen))
    retain(tmp_path/'selected-starts.npz',dict(candidates=starts))
    evaluator=Evaluator(AnalyticObjective(),tmp_path)
    with pytest.raises(BudgetDone):joint.run(evaluator,starts,candidates,losses,np.random.default_rng(12))
    row['search_evidence']=evaluator.close()
    report=joint.validate(tmp_path,row)
    assert report['waves']==2 and report['updates']==2 and report['partial_final_chunks']==2
    filename=tmp_path/row['search_evidence']['evaluation_shards'][0]['file']
    with np.load(filename) as d:changed={k:d[k] for k in d.files}
    changed['grad'][0,0]+=.1
    np.savez(filename,**changed)
    with pytest.raises(AssertionError):joint.validate(tmp_path,row)


def test_actual_assets_match_hdf5_and_public_context_without_scoring(monkeypatch):
    monkeypatch.setenv('JAX_PLATFORMS','cpu')
    import jax
    jax.config.update('jax_enable_x64',True)
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    b=prior.load(ROOT/'run_data/exp092/reference')
    assert len(b['entries'])==28863 and len(set(b['topology']))==11678
    obj=Objective(UIFOProblem(topology_seed=423),max_time=14400,verbose=0)
    x,a,r=prior.generate(b,obj.problem_spec['params']['topology'],obj.bounds,obj.optimization_pairs,201105)
    assert x.shape==(1024,obj.n_params) and np.isfinite(x).all() and obj.eval_count==0
    assert r['asset_hashes']==prior.HASHES and a['matched'][:768].any(axis=1).all()


def test_initialize_uses_only_public_warmups_before_logging(tmp_path,monkeypatch):
    class Screen:
        eval_count=0
        budget_exceeded=False
        problem_spec={'params':{'size':3,'topology':'AA-X'}}
        bounds=np.array([[0,0],[1,1]])
        optimization_pairs=[('a','x'),('b','y')]
        def __init__(self):self.calls=[];self.time_steps=[];self.started=False
        def set_space_mode(self,mode):
            assert mode and not self.started;self.calls.append('space')
        def warmup_vmap_value_aux(self,batch_size):
            assert not self.started and batch_size==8;self.calls.append('value_warmup')
        def warmup_vmap_value_and_grad_aux(self,batch_size):
            assert not self.started and batch_size==4;self.calls.append('gradient_warmup')
        def start_logging(self):
            assert self.eval_count==0;self.started=True;self.calls.append('logging')
        def vmap_value_aux(self,x):
            assert self.started;self.eval_count+=len(x);self.time_steps.append(self.eval_count/8)
            return np.sum(x*x,axis=1),dict(is_feasible=np.ones(len(x),bool),penalty=np.zeros(len(x)))
    monkeypatch.setattr(prior,'load',lambda _:bank())
    obj=Screen();row={'donor_excluded_topologies':['AC-X']}
    starts,candidates,merits=joint.initialize(obj,tmp_path,tmp_path,row,12)
    assert obj.calls==['space','value_warmup','gradient_warmup','logging'] and obj.eval_count==1024
    assert starts.shape==(16,2) and merits.shape==(1024,)
    with np.load(tmp_path/'joint-proposals.npz') as saved:
        assert set(saved['source_groups'][:768])=={'AB-X'}

"""Analytic policy, lifecycle and retained-call regressions; no physics calls."""
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from lab.trust_basin_method import policy as p
from lab.trust_basin_method.algorithm import Algorithm
from lab.trust_basin_method.evaluation import BudgetDone, Evaluator
from lab.trust_basin_validation import checked_calls, mechanism, numeric


def state(point=1., gradient=1.):
    return p.new_state(np.full((16,2),point),np.ones(16),np.full((16,2),gradient))


def test_small_quasi_newton_step_is_never_enlarged():
    s=state(gradient=1e-5)
    trial=p.proposal(s)
    np.testing.assert_allclose(trial-s['x'],-1e-5,rtol=0,atol=1e-16)


def test_secant_rejects_near_orthogonality_and_clears_invalid_memory():
    assert not p.admissible_pair(np.array([1.,0.]),np.array([1e-12,1.]))
    s=state();s['count'][:]=1;s['s'][:,0]=[1.,0.];s['y'][:,0]=[-1.,0.]
    trial=p.proposal(s)
    after,accepted,_=p.advance(s,trial,s['loss']+1,s['gradient'],np.ones(16,bool))
    assert not accepted.any() and not after['count'].any()
    assert not after['s'].any() and not after['y'].any()
    assert np.array_equal(after['x'],s['x'])


def test_accepted_secant_has_subsequent_productive_use():
    x=np.full((16,2),1.)
    s=p.new_state(x,.5*np.sum(x*x,axis=1),x)
    for _ in range(2):
        trial=p.proposal(s)
        after,accepted,pairs=p.advance(s,trial,.5*np.sum(trial*trial,axis=1),trial,np.ones(16,bool))
        assert accepted.all() and pairs.all()
        s=after
    assert (s['count']==2).all() and (s['age']==2).all()


def test_invalid_derivative_cannot_replace_healthy_parent():
    s=state();trial=p.proposal(s)
    after,accepted,_=p.advance(s,trial,np.zeros(16),np.full((16,2),np.nan),np.ones(16,bool))
    assert not accepted.any()
    for key in ('x','loss','gradient'):
        assert np.array_equal(after[key],s[key])


def test_stalled_incumbent_live_slot_can_renew():
    s=state();s['loss']=np.arange(16.);s['failures'][0]=32
    targets=p.renewal_targets(s)
    assert targets.tolist()==[0]
    after,valid=p.renew(s,targets,np.array([[2.,2.]]),np.array([4.]),np.array([[2.,2.]]),np.ones(1,bool))
    assert valid.all() and after['loss'][0]==4.


def test_initial_selection_requires_distinct_nonzero_finite_starts():
    points=np.arange(128.).reshape(64,2);loss=np.arange(64.);grad=np.ones((64,2));flags=np.ones(64,bool)
    points[1]=points[0];grad[2]=0;grad[3]=np.nan
    chosen=p.initial_selection(points,loss,grad,flags)
    assert len(chosen)==16 and not {1,2,3}&set(chosen)
    with pytest.raises(ValueError,match='distinct'):
        p.initial_selection(np.zeros((64,2)),loss,np.ones_like(grad),flags)


class FakeObjective:
    """Documented surface with deterministic admitted calls and immutable arrays."""
    bounds=np.array([[-2.,-2.],[2.,2.]])
    optimization_pairs=[('a','power'),('b','tuning')]
    problem_spec={'params':{'topology':'AB'}}

    def __init__(self,max_time=180):
        self.max_time=max_time;self.time_elapsed=0.;self.eval_count=0
        self.time_steps=[];self.trace=[];self.started=False;self.events=[]

    @property
    def budget_exceeded(self):return self.time_elapsed>=self.max_time

    def set_space_mode(self,*args,**kwargs):
        assert not self.started;self.events.append('space')

    def warmup_vmap_value_aux(self,**kwargs):
        assert not self.started;self.events.append('value warmup')

    def warmup_vmap_value_and_grad_aux(self,**kwargs):
        assert not self.started;self.events.append('gradient warmup')

    def start_logging(self):
        assert not self.started and not self.eval_count
        self.started=True;self.events.append('logging')

    def call(self,points,gradient=False):
        assert self.started and not self.budget_exceeded
        points=np.asarray(points);loss=.5*np.sum(points*points,axis=1)
        flags=np.ones(len(points),bool);flags.flags.writeable=False
        self.eval_count+=len(points);self.time_elapsed+=1.;self.time_steps.append(self.time_elapsed)
        self.trace.append(dict(seconds=self.time_elapsed,losses=loss.tolist(),feasible=flags.tolist()))
        aux={'is_feasible':flags}
        return (loss,points.copy(),aux) if gradient else (loss,aux)

    def vmap_value_aux(self,points):return self.call(points)
    def vmap_value_and_grad_aux(self,points):return self.call(points,True)


def test_partial_request_preserves_admitted_winning_call():
    o=FakeObjective(1);o.start_logging();e=Evaluator(o,1)
    with pytest.raises(BudgetDone):e.evaluate(np.arange(24.).reshape(12,2))
    assert e.best_eval_count==1 and e.best_receipt['best_call_points'].shape==(8,2)
    assert e.best_loss==.5 and o.eval_count==8


def test_exact_arithmetic_rejects_even_one_ulp():
    with pytest.raises(ValueError,match='exact'):
        numeric(np.array([1.]),np.array([np.nextafter(1.,2.)]),'state')
    numeric(np.array([np.nan,np.inf]),np.array([np.nan,np.inf]),'state')


def test_call_cardinality_cannot_truncate_validation():
    a=dict(call_start=np.array([1,9]),call_seconds=np.array([1.]),
           call_loss=np.ones((2,8)),call_flags=np.ones((2,8),bool),loss=np.ones(16),flags=np.ones(16,bool))
    with pytest.raises(ValueError,match='cardinality'):checked_calls(a,{})


@pytest.mark.parametrize('key',['pool','points','trial'])
def test_short_renewal_padding_binds_declared_coordinates_and_calls(key):
    declared=np.array([[1.,2.],[3.,4.]])
    padded=np.array([[1.,2.],[3.,4.],[3.,4.],[3.,4.]])
    a=dict(call_start=np.array([1]),call_seconds=np.array([1.]),
           call_loss=np.ones((1,4)),call_flags=np.ones((1,4),bool),
           call_points=padded[None,:,:].copy(),loss=np.ones(2),flags=np.ones(2,bool))
    a[key]=declared.copy()
    raws={1:dict(seconds=1.,losses=[1.]*4,feasible=[True]*4)}
    checked_calls(a,raws)
    a['call_points'][0,0,0]+=.1
    with pytest.raises(ValueError,match='coordinates differ'):checked_calls(a,raws)
    a['call_points']=padded[None,:,:].copy();a[key][0,0]+=.1
    with pytest.raises(ValueError,match='coordinates differ'):checked_calls(a,raws)


def test_short_renewal_rejects_wrong_padding_and_extra_full_call():
    declared=np.array([[1.,2.],[3.,4.]])
    padded=np.array([[1.,2.],[3.,4.],[3.,4.],[3.,4.]])
    a=dict(call_start=np.array([1]),call_seconds=np.array([1.]),
           call_loss=np.ones((1,4)),call_flags=np.ones((1,4),bool),
           call_points=padded[None,:,:].copy(),points=declared,loss=np.ones(2),flags=np.ones(2,bool))
    raws={1:dict(seconds=1.,losses=[1.]*4,feasible=[True]*4)}
    a['call_points'][0,3]=declared[0]
    with pytest.raises(ValueError,match='padding'):checked_calls(a,raws)
    a.update(call_start=np.array([1,5]),call_seconds=np.array([1.,2.]),
             call_loss=np.ones((2,4)),call_flags=np.ones((2,4),bool),
             call_points=np.stack([padded,padded]))
    with pytest.raises(ValueError,match='cardinality'):checked_calls(a,raws)


def run_fake(monkeypatch,tmp_path,*,official=False,qualification=False):
    import lab.trust_basin_method.algorithm as module
    class Donors:
        def __init__(self,assets):pass
        def close(self):pass
        def starts(self,*args):
            points=np.linspace(-1.,1.,256).reshape(128,2)
            return points,['public-donor']*128
    monkeypatch.setattr(module,'Donors',Donors)
    if official:
        monkeypatch.setattr(module.tempfile,'mkdtemp',lambda **kwargs:str(tmp_path/'official'))
    a=Algorithm(tmp_path)
    if qualification:a.set_qualification_mode()
    if not official:a.set_evidence_directory(tmp_path/'method-state')
    o=FakeObjective(600 if qualification else 180);bounded=a.optimize(o,random_seed=506000)
    return a,o,bounded


def test_ordinary_invocation_needs_no_research_setter(monkeypatch,tmp_path):
    a,o,bounded=run_fake(monkeypatch,tmp_path,official=True)
    assert o.events==['space','value warmup','gradient warmup','logging']
    assert a.report['qualification_productive'] and a.report['curvature_continued_steps']>0
    assert bounded.shape==(2,) and (tmp_path/'official/method-state/summary.json').is_file()


def test_fake_method_replay_and_winning_coordinate_tamper(monkeypatch,tmp_path):
    from lab.final_round_campaign.validation import sha
    a,o,_=run_fake(monkeypatch,tmp_path)
    output=tmp_path;root=tmp_path/'frozen';source=Path(__file__).resolve().parents[1]
    for name in a.report['source']['files']:
        dst=root/'repo/lab'/name;dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/name,dst)
    (output/'trace.json').write_text(json.dumps({'trace':o.trace}))
    result=dict(method_evidence=a.report,execution_fork=a.module.source_fork,
                identity=dict(bounds=o.bounds.tolist(),optimization_pairs=o.optimization_pairs),
                endpoint=dict(score=float(a.report['initial_best'])))
    assignment=dict(qualification=False,stop_seconds=o.max_time)
    receipt=mechanism(root,output,assignment,result)
    assert receipt['copied_continuations_exact']>0 and receipt['retained_curvature_continued_steps']>0
    final=output/'method-state/final.npz'
    with np.load(final) as archive:data={k:archive[k] for k in archive.files}
    data['best_point']=data['best_point']+.1
    np.savez_compressed(final,**data)
    a.report['final_state_sha256']=sha(final)
    (output/'method-state/summary.json').write_text(json.dumps(a.report))
    with pytest.raises(ValueError,match='winning coordinate'):
        mechanism(root,output,assignment,result)


def test_isolated_packaged_entrypoint_reuses_instance_without_research_hooks(tmp_path):
    import inspect
    import subprocess
    import sys
    import zipfile
    from lab.trust_basin_package import build
    package=tmp_path/'MTB.zip';build(package)
    directory=tmp_path/'participant';directory.mkdir()
    with zipfile.ZipFile(package) as archive:
        archive.extractall(directory)
        for name in archive.namelist():
            if name.endswith('.py'):
                import ast
                tree=ast.parse(archive.read(name))
                assert not any(isinstance(node,ast.Call) and isinstance(node.func,ast.Name)
                               and node.func.id in ('exec','eval','compile') for node in ast.walk(tree))
    script='''import sys,numpy as np
sys.path.insert(0,sys.argv[1])
from submission import MyAlgorithm
import lab.trust_basin_method.algorithm as module
class Donors:
    def __init__(self,assets):pass
    def close(self):pass
    def starts(self,*args):return np.linspace(-1.,1.,256).reshape(128,2),['donor']*128
module.Donors=Donors
'''+inspect.getsource(FakeObjective)+'''
algorithm=MyAlgorithm()
for _ in range(2):
    objective=FakeObjective()
    answer=algorithm.optimize(objective,random_seed=506000)
    assert answer.shape==(2,)
    assert algorithm.algorithm.report['qualification_productive']
assert all(not name.startswith('lab.') or str(module.__file__).startswith(sys.argv[1])
           for name,module in sys.modules.items() if getattr(module,'__file__',None))
'''
    result=subprocess.run([sys.executable,'-I','-c',script,str(directory)],capture_output=True,text=True,timeout=60)
    assert result.returncode==0,result.stderr


def test_dense_fake_qualification_replays_actual_curvature_use_and_recovery(monkeypatch,tmp_path):
    a,o,_=run_fake(monkeypatch,tmp_path,qualification=True)
    root=tmp_path/'frozen';source=Path(__file__).resolve().parents[1]
    for name in a.report['source']['files']:
        dst=root/'repo/lab'/name;dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/name,dst)
    (tmp_path/'trace.json').write_text(json.dumps({'trace':o.trace}))
    with np.load(tmp_path/'method-state/final.npz') as final:best=float(final['best_loss'])
    result=dict(method_evidence=a.report,execution_fork=a.module.source_fork,
                identity=dict(bounds=o.bounds.tolist(),optimization_pairs=o.optimization_pairs),
                endpoint=dict(score=best))
    receipt=mechanism(root,tmp_path,dict(qualification=True,stop_seconds=600),result)
    assert receipt['qualification_productive'] and receipt['retained_curvature_continued_steps']>0
    assert a.report['renewal_attempts']>0 and a.report['renewals']>0

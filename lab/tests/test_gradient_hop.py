"""Analytic chart checks, complete policy replay and bounded campaign closure."""
import json
from pathlib import Path
import shutil
import numpy as np
import pytest
from lab.gradient_hop_method import algorithm
from lab.gradient_hop_method.policy import Space,directions,acceptable,hop
from lab.gradient_hop_method.evaluation import Evaluator
from lab.gradient_hop_validation import mechanism
from lab.gradient_hop_campaign.prepare import specialize


def test_physical_log_gradient_matches_finite_difference():
    space = Space([[.01,-2],[100,2]],[['mass','mass'],['mirror','tuning']])
    x = np.array([[.3,.7]])
    physical = space.decode(x)
    analytical = space.gradient(x,2*physical)
    numerical = np.empty_like(x)
    for k in range(2):
        shift = np.zeros_like(x); shift[0,k] = 1e-6
        numerical[0,k] = (np.square(space.decode(x+shift)).sum()-np.square(space.decode(x-shift)).sum())/2e-6
    np.testing.assert_allclose(analytical,numerical,rtol=1e-8)


def test_projected_conjugate_direction_descends_and_respects_boundaries():
    x = np.array([[0.,1.,.5],[.5,.5,.5]])
    g = np.array([[3.,-4.,2.],[1.,2.,3.]])
    d,p,beta = directions(x,g,-g,np.ones_like(g),np.zeros(2,bool))
    assert d[0,0]==d[0,1]==0 and np.max(np.abs(d))<=.05+1e-15
    assert np.all(np.einsum('ij,ij->i',g,d)<0)


def test_armijo_decrease_cannot_destroy_feasible_parent():
    assert not acceptable(np.array([1.]),np.array([.25]),np.array([[1.]]),
        np.array([[-.1]]),np.array([.1]),np.array([1.1]))[0]


def test_hop_never_selects_incumbent_slot():
    for seed in range(10):
        row = hop(np.full((8,3),.5),np.arange(8),[np.arange(3)],0,np.random.default_rng(seed))
        assert row[0]==7 and row[1]==0 and np.all((row[-1]>=0)&(row[-1]<=1))


def test_objective_read_only_feasibility_arrays_are_not_modified():
    objective = Quadratic(); objective.start_logging()
    original = objective.evaluation
    def read_only(points):
        loss,gradient,aux = original(points)
        aux['is_feasible'].setflags(write=False)
        return loss,gradient,aux
    objective.evaluation = read_only
    space = Space(objective.bounds,objective.optimization_pairs)
    evaluator = Evaluator(objective,space)
    values = evaluator.evaluate(np.full((8,2),.5))
    assert values[2].all() and evaluator.value_batches==1


class Quadratic:
    bounds = [[0.,0.],[1.,1.]]
    optimization_pairs = [['a','tuning'],['b','angle']]
    problem_spec = {'params':{'topology':'AB'}}
    power_thresholds = {'x':1.}
    eval_count = 0; time_elapsed = 0.; max_time = 350.
    def __init__(self): self.started = False; self.time_steps = []
    @property
    def budget_exceeded(self): return self.time_elapsed>=self.max_time
    def set_space_mode(self,value): assert not value and not self.started
    def warmup_vmap_value_aux(self,batch_size): assert batch_size==8 and not self.started
    def warmup_vmap_value_and_grad_aux(self,batch_size): assert batch_size==4 and not self.started
    def start_logging(self): assert self.eval_count==0; self.started = True
    def evaluation(self,x):
        assert self.started
        x = np.asarray(x); self.eval_count += len(x); self.time_elapsed += 1
        self.time_steps.append(self.time_elapsed)
        delta = x-np.array([.2,.3])
        return np.square(delta).sum(axis=1),2*delta,dict(is_feasible=np.ones(len(x),bool),power_values={'x':np.zeros((len(x),1))})
    def vmap_value_aux(self,x):
        loss,grad,aux = self.evaluation(x); return loss,aux
    def vmap_value_and_grad_aux(self,x): return self.evaluation(x)


@pytest.fixture
def completed(tmp_path,monkeypatch):
    class Donors:
        def __init__(self,assets): pass
        def starts(self,*args): return np.random.default_rng(5).uniform(.4,.9,(128,2)),['AB']*128
        def close(self): pass
    monkeypatch.setattr(algorithm,'Donors',Donors)
    method = algorithm.Algorithm(tmp_path)
    method.set_qualification_mode(); method.set_evidence_directory(tmp_path/'result/method-state')
    objective = Quadratic(); point = method.optimize(objective,random_seed=7)
    assert np.isfinite(point).all() and objective.time_elapsed>=350
    root = Path(algorithm.__file__).parents[1]
    for name in method.report['source']['files']:
        target = tmp_path/'repo/lab'/name; target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/name,target)
    result = dict(method_evidence=method.report,execution_fork=method.module.source_fork,
        identity=dict(bounds=objective.bounds,optimization_pairs=objective.optimization_pairs))
    return tmp_path,method,result


def test_complete_gradient_hop_loop_replays_without_objective(completed):
    root,method,result = completed
    receipt = mechanism(root,root/'result',dict(qualification=True),result)
    assert receipt['verified_local_transitions']>=2 and receipt['verified_refinement_updates']>=2
    assert receipt['gradient_calls']>0 and receipt['objective_evaluations']==0
    assert method.report['adam_steps']==0


def test_tampered_transition_is_rejected(completed):
    root,method,result = completed
    path = root/'result/method-state'/method.report['transitions'][0]['file']
    with path.open('ab') as stream: stream.write(b'tamper')
    with pytest.raises(ValueError,match='hash'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_specialization_keeps_fifteen_hour_bound_and_three_full_stages():
    base = Path(__file__).parents[2]/'run_data/pbs-20261004/retained-v1/repo/lab/block_basin_campaign'
    contract = specialize('contract',(base/'contract.py').read_text())
    namespace = {}; exec(contract,namespace)
    assert namespace['CAMPAIGN']=='GHB-20261005'
    assert namespace['GPU_SECONDS']==53040<=54000
    assert namespace['epoch'](namespace['SCIENCE_FINISH'])-namespace['epoch'](namespace['LATEST'])>=52800
    assert 'len(rows) != 4' in contract and '[True,False,False,False]' in contract

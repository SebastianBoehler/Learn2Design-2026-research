"""Real array ownership, complete Adam continuation and differential replay."""
import json
from pathlib import Path
import shutil
import numpy as np
import pytest
from lab.gradient_de_method import algorithm
from lab.gradient_de_method.policy import Space,update,proposals,select
from lab.gradient_de_method.evaluation import Evaluator,BudgetDone
from lab.gradient_de_validation import mechanism


class Quadratic:
    bounds = [[0.,0.],[1.,1.]]
    optimization_pairs = [['a','tuning'],['b','angle']]
    problem_spec = {'params':{'topology':'AB'}}
    power_thresholds = {'x':1.}
    max_time = 650.
    def __init__(self):
        self.started = False; self.time_steps = []; self.trace = []; self.eval_count = 0; self.time_elapsed = 0.
    @property
    def budget_exceeded(self): return self.time_elapsed>=self.max_time
    @property
    def budget_progress_fraction(self): return min(1.,self.time_elapsed/self.max_time)
    def set_space_mode(self,value): assert not value and not self.started
    def warmup_vmap_value_aux(self,batch_size): assert batch_size==8 and not self.started
    def warmup_vmap_value_and_grad_aux(self,batch_size): assert batch_size==4 and not self.started
    def start_logging(self): assert self.eval_count==0; self.started = True
    def evaluation(self,x):
        assert self.started
        x = np.asarray(x); self.eval_count += len(x); self.time_elapsed += 1
        self.time_steps.append(self.time_elapsed)
        delta = x-np.array([.2,.3])
        loss,gradient,flags = np.square(delta).sum(axis=1),2*delta,np.ones(len(x),bool)
        self.trace.append(dict(losses=loss.tolist(),feasible=flags.tolist(),seconds=self.time_elapsed))
        for value in (loss,gradient,flags): value.setflags(write=False)
        return loss,gradient,dict(is_feasible=flags,power_values={'x':np.zeros((len(x),1))})
    def vmap_value_aux(self,x):
        loss,grad,aux = self.evaluation(x); return loss,aux
    def vmap_value_and_grad_aux(self,x): return self.evaluation(x)


def test_physical_log_gradient_matches_finite_difference():
    space = Space([[.01,-2],[100,2]],[['mass','mass'],['mirror','tuning']])
    x = np.array([[.3,.7]]); physical = space.decode(x)
    numerical = np.empty_like(x)
    for k in range(2):
        shift = np.zeros_like(x); shift[0,k] = 1e-6
        numerical[0,k] = (np.square(space.decode(x+shift)).sum()-np.square(space.decode(x-shift)).sum())/2e-6
    np.testing.assert_allclose(space.gradient(x,2*physical),numerical,rtol=1e-8)


@pytest.mark.parametrize('gradients',[False,True])
def test_read_only_outputs_and_padding_are_supported(gradients):
    objective = Quadratic(); objective.start_logging()
    evaluator = Evaluator(objective,Space(objective.bounds,objective.optimization_pairs))
    loss,gradient,flags,violation,score = evaluator.evaluate(np.full((3,2),.5),gradients)
    assert len(loss)==len(gradient)==len(flags)==len(score)==3
    assert flags.all() and objective.eval_count==(4 if gradients else 8)
    assert evaluator.best_point.shape==(2,)


def test_late_call_does_not_create_a_feasible_incumbent():
    objective = Quadratic(); objective.max_time = .5; objective.start_logging()
    evaluator = Evaluator(objective,Space(objective.bounds,objective.optimization_pairs))
    with pytest.raises(BudgetDone): evaluator.evaluate(np.full((3,2),.5))
    assert evaluator.best_point is None and objective.eval_count==8


def test_qualification_prefix_excludes_late_batch_under_nominal_budget():
    objective = Quadratic(); objective.max_time = 14400.; objective.time_elapsed = 599.5
    objective.start_logging()
    evaluator = Evaluator(objective,Space(objective.bounds,objective.optimization_pairs),horizon=600)
    with pytest.raises(BudgetDone): evaluator.evaluate(np.full((4,2),.2),True)
    assert evaluator.best_point is None and objective.time_elapsed==600.5
    assert not objective.budget_exceeded and objective.eval_count==4


def test_scored_incumbent_uses_public_feasibility_independently_of_power_mask():
    objective = Quadratic(); objective.start_logging()
    original = objective.evaluation
    def nonfinite_power(points):
        loss,gradient,aux = original(points)
        aux['power_values']['x'][:] = np.nan
        return loss,gradient,aux
    objective.evaluation = nonfinite_power
    evaluator = Evaluator(objective,Space(objective.bounds,objective.optimization_pairs))
    values = evaluator.evaluate(np.full((4,2),.2),True)
    assert not values[2].any() and evaluator.best_point is not None


def test_adam_retains_moments_and_age_across_continuation():
    x = np.full((2,2),.5); m,v = np.zeros_like(x),np.zeros_like(x); age = np.zeros(2,dtype=int)
    g = np.array([[.3,.1],[-.4,.2]])
    first = update(x,m,v,age,g,.1)
    second = update(*first,g,.2)
    np.testing.assert_array_equal(second[3],[2,2])
    np.testing.assert_allclose(second[1],.9*first[1]+.1*g)
    assert not np.array_equal(second[0],update(first[0],m,v,age,g,.2)[0])


def test_nonfinite_gradients_are_declared_zero_coordinate_updates():
    x = np.array([[0.,1.,.5]]); g = np.array([[2.,-3.,np.nan]])
    after = update(x,np.zeros_like(x),np.zeros_like(x),np.zeros(1,dtype=int),g,.2)
    assert np.isfinite(after[0]).all() and np.array_equal(after[0],x)


def test_differential_proposals_preserve_incumbent_and_use_distinct_donors():
    x = np.random.default_rng(8).uniform(size=(16,5))
    targets,children,donors,masks,incumbent = proposals(x,np.arange(16),[np.arange(3),np.arange(3,5)],np.random.default_rng(7))
    assert len(set(targets))==4 and incumbent not in targets
    assert ((children>=0)&(children<=1)).all() and masks.any(axis=1).all()
    for target,abc in zip(targets,donors): assert len(set(abc))==3 and target not in abc


def test_admission_copies_complete_child_state_and_preserves_other_parents():
    parent = algorithm.state(np.full((16,2),.7)); child = algorithm.state(np.full((4,2),.2))
    child['m'][:] = 3.; child['v'][:] = 4.; child['age'][:] = 11
    targets = np.array([12,13,14,15])
    after,scores,keep = select(parent,child,targets,np.ones(16),np.array([.5,2.,.4,3.]))
    assert keep.tolist()==[True,False,True,False]
    for key in parent:
        np.testing.assert_array_equal(after[key][12],child[key][0])
        np.testing.assert_array_equal(after[key][13],parent[key][13])
    assert after['age'][12]==11 and scores[12]==.5


@pytest.fixture
def completed(tmp_path,monkeypatch):
    class Donors:
        def __init__(self,assets): pass
        def starts(self,*args): return np.random.default_rng(5).uniform(.4,.9,(128,2)),['AB']*128
        def close(self): pass
    monkeypatch.setattr(algorithm,'Donors',Donors)
    method = algorithm.Algorithm(tmp_path)
    method.set_qualification_mode(); method.set_evidence_directory(tmp_path/'result/method-state')
    objective = Quadratic(); objective.max_time = 600.; point = method.optimize(objective,random_seed=7)
    (tmp_path/'result/trace.json').write_text(json.dumps(dict(trace=objective.trace)))
    assert np.isfinite(point).all() and objective.time_elapsed>=objective.max_time
    root = Path(algorithm.__file__).parents[1]
    for name in method.report['source']['files']:
        target = tmp_path/'repo/lab'/name; target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/name,target)
    result = dict(method_evidence=method.report,execution_fork=method.module.source_fork,
        identity=dict(bounds=objective.bounds,optimization_pairs=objective.optimization_pairs))
    return tmp_path,method,result


def rewrite_transition(root,method,result,predicate,mutate):
    directory = root/'result/method-state'
    row = next(row for row in method.report['transitions'] if predicate(row))
    path = directory/row['file']
    with np.load(path,allow_pickle=False) as archive: values = {key:archive[key].copy() for key in archive.files}
    mutate(values)
    with path.open('wb') as stream: np.savez_compressed(stream,**values)
    import hashlib
    row['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    (directory/'summary.json').write_text(json.dumps(method.report,allow_nan=False))


def test_self_consistent_best_child_tampering_is_rejected(completed):
    root,method,result = completed
    def mutate(values):
        values['child_best_x'][0,0] += .001
    rewrite_transition(root,method,result,lambda row:row['step']==-2,mutate)
    with pytest.raises(ValueError,match='best child state'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_child_best_score_tampering_is_rejected(completed):
    root,method,result = completed
    def mutate(values): values['child_scores'][0] -= .1
    rewrite_transition(root,method,result,lambda row:row['step']==-2,mutate)
    with pytest.raises(ValueError,match='best child score'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_measured_losses_must_match_objective_raw(completed):
    root,method,result = completed
    path = root/'result/trace.json'; trace = json.loads(path.read_text())
    trace['trace'][0]['losses'][0] += .1
    path.write_text(json.dumps(trace))
    with pytest.raises(ValueError,match='Objective raw'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_aggregate_admission_count_must_match_replayed_selections(completed):
    root,method,result = completed
    method.report['admissions'] += 1
    (root/'result/method-state/summary.json').write_text(json.dumps(method.report,allow_nan=False))
    with pytest.raises(ValueError,match='generation'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_json_encoded_nonfinite_raw_losses_do_not_break_final_replay(completed):
    root,method,result = completed
    path = root/'result/trace.json'; trace = json.loads(path.read_text())
    trace['trace'].append(dict(seconds=600.,losses=['Infinity','-Infinity',None],feasible=[True]*3))
    path.write_text(json.dumps(trace))
    receipt = mechanism(root,root/'result',dict(qualification=True,stop_seconds=600),result)
    assert receipt['objective_evaluations']==0


def test_complete_policy_replays_without_objective(completed):
    root,method,result = completed
    receipt = mechanism(root,root/'result',dict(qualification=True,stop_seconds=600),result)
    assert receipt['verified_selection_batches']>=2 and receipt['verified_parent_continuations']>=2
    assert receipt['verified_child_updates']>=32 and receipt['objective_evaluations']==0
    assert method.report['parent_updates']>=128


def test_tampered_transition_is_rejected(completed):
    root,method,result = completed
    path = root/'result/method-state'/method.report['transitions'][1]['file']
    with path.open('ab') as stream: stream.write(b'tamper')
    with pytest.raises(ValueError,match='hash'):
        mechanism(root,root/'result',dict(qualification=True),result)


def test_source_dependency_tampering_is_rejected(completed):
    root,method,result = completed
    source = next(iter(method.report['source']['files']))
    with (root/'repo/lab'/source).open('ab') as stream: stream.write(b'tamper')
    with pytest.raises(ValueError,match='dependency'):
        mechanism(root,root/'result',dict(qualification=True),result)

"""Meaningful bounded chart, selection and actual algorithm lifecycle checks."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.block_basin_method.space import Space,select,merit
from lab.block_basin_method.algorithm import Algorithm


def test_log_physical_chart_roundtrip_and_boundary_poll():
    space=Space([[.01,1e-12,-360],[200,1-1e-12,360]],
                [('m11sus','mass'),('m11','reflectivity'),('m11','tuning')])
    x=np.asarray([[.01,1e-12,-360],[200,1-1e-12,360]])
    assert np.allclose(space.decode(space.encode(x)),x,rtol=1e-12)
    points,blocks=space.proposals(space.encode(x),np.full((2,len(space.groups)),.02),0,np.random.default_rng(1))
    assert np.all((points>=0)&(points<=1))
    assert np.any(points!=space.encode(x)[:,None,:])
    assert len(space.groups)==1


def test_actual_selection_preserves_rejected_parent_and_changes_radius():
    before=np.asarray([[.1],[.9]]); scores=np.asarray([.2,.3]); radii=np.asarray([[.02],[.02]])
    trials=np.asarray([[[.08],[.12]],[[.88],[.92]]]); values=np.asarray([[.4,.1],[.4,np.inf]])
    x,m,r,picks,ok=select(before,scores,trials,values,radii,np.zeros(2,int))
    assert np.array_equal(x,[[.12],[.9]]) and np.array_equal(m,[.1,.3])
    assert np.allclose(r[:,0],[.024,.01]) and np.array_equal(ok,[True,False])
    values=merit([1e12,-1],[True,False],[0,100])
    assert values[0]<values[1]  # Feasibility wins even for very large finite loss.


def test_new_algorithm_uses_only_logged_value_calls_and_retains_state(tmp_path,monkeypatch):
    from lab.block_basin_method import algorithm as module
    class Donors:
        def __init__(self,path): pass
        def starts(self,*args): return np.linspace(.05,.95,128)[:,None],[str(i) for i in range(128)]
        def close(self): pass
    monkeypatch.setattr(module,'Donors',Donors)
    class Objective:
        bounds=[[0],[1]]; optimization_pairs=[('mirror','reflectivity')]
        problem_spec={}; power_thresholds={'hard':1}; time_elapsed=0; eval_count=0; started=False
        def set_space_mode(self,unbounded): assert unbounded is False and not self.started
        def warmup_vmap_value_aux(self,batch_size): assert batch_size==8 and not self.started
        def start_logging(self): assert not self.eval_count; self.started=True
        @property
        def budget_exceeded(self): return self.time_elapsed>=160
        def vmap_value_aux(self,x):
            assert self.started and len(x)==8
            self.time_elapsed+=1; self.eval_count+=len(x)
            v=(np.asarray(x)[:,0]-.8)**2
            return v,dict(is_feasible=np.ones(8,bool),power_values={'hard':np.ones((8,1))*.5})
    method=Algorithm(tmp_path); method.set_evidence_directory(tmp_path/'state')
    method.set_qualification_mode(); method.optimize(Objective(),random_seed=3)
    report=method.get_execution_evidence()
    assert report['mechanism_executed'] and report['accepted_moves']>0 and report['gradient_calls']==0
    assert len(report['transitions'])>2 and (tmp_path/'state/final.npz').exists()
    with pytest.raises(FileExistsError): method.optimize(Objective(),random_seed=3)


def test_own_validator_replays_generation_and_detects_tampering(tmp_path,monkeypatch):
    import json
    from pathlib import Path
    from lab.block_basin_method import algorithm as module
    from lab.block_basin_validation import mechanism
    from lab.final_round_campaign.validation import sha
    class Donors:
        def __init__(self,path): pass
        def starts(self,*args): return np.linspace(.05,.95,128)[:,None],[str(i) for i in range(128)]
        def close(self): pass
    monkeypatch.setattr(module,'Donors',Donors)
    class Objective:
        bounds=[[0],[1]]; optimization_pairs=[('m11','reflectivity')]
        problem_spec={}; power_thresholds={'hard':1}; time_elapsed=0
        def set_space_mode(self,mode): assert not mode
        def warmup_vmap_value_aux(self,batch_size): pass
        def start_logging(self): pass
        @property
        def budget_exceeded(self): return self.time_elapsed>=160
        def vmap_value_aux(self,x):
            self.time_elapsed+=1
            return (np.asarray(x)[:,0]-.8)**2,dict(is_feasible=np.ones(8,bool),power_values={'hard':np.zeros((8,1))})
    output=tmp_path/'output';output.mkdir()
    method=Algorithm(tmp_path); method.set_evidence_directory(output/'method-state')
    method.set_qualification_mode();method.optimize(Objective(),random_seed=2)
    source=tmp_path/'repo/lab/block_basin_method';source.mkdir(parents=True)
    for file in Path(module.__file__).parent.glob('*.py'): (source/file.name).write_bytes(file.read_bytes())
    result=dict(method_evidence=method.report,execution_fork=method.module.source_fork,
                identity=dict(bounds=Objective.bounds,optimization_pairs=Objective.optimization_pairs))
    assignment=dict(method='PBS',qualification=True)
    assert mechanism(tmp_path,output,assignment,result)['verified_transitions']>2
    report=method.report
    path=output/'method-state'/report['transitions'][0]['file']
    with np.load(path,allow_pickle=False) as loaded: arrays=dict(loaded)
    arrays['after'][0,0]=.7
    with path.open('wb') as stream: np.savez_compressed(stream,**arrays)
    report['transitions'][0]['sha256']=sha(path)
    (output/'method-state/summary.json').write_text(json.dumps(report))
    with pytest.raises(ValueError,match='selection/adaptation'):
        mechanism(tmp_path,output,assignment,result)

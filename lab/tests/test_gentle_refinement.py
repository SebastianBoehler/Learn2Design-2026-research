"""EXP123 intervention, finite gates, evidence checks and durable allocation."""
import copy
from pathlib import Path
import subprocess
import sys
import zipfile
import numpy as np
import pytest
from lab.gentle_refinement import gates,policy
from lab.gentle_refinement.protocol import assignments,LIMIT,PREFIX
from lab.probe_allocation.protocol import ZIP_PATH
from lab.probe_allocation.plan import prepare_plan
from lab.tests.test_probe_allocation import ProbeAlgorithm,ProbeObjective


def test_schedule():
    cases = [case for index in range(12) for case in assignments(index).values()]
    assert sum(case['stop_seconds'] for case in cases)==90*3600
    assert 2*LIMIT+300<=96*3600
    assert {case['topology_seed'] for case in cases}=={406,408,409,410}
    assert assignments(11)['a']['optimizer_seed']==160103
    assert all(case['optimizer_seed']==case['proposal_seed'] for case in cases)
    with pytest.raises(ValueError):
        assignments(12)


@pytest.mark.parametrize('method,rate',[('D',.1),('R',.2)])
def test_only_refinement_rate_changes_and_restores(monkeypatch,method,rate):
    from lab.probe_allocation import variants
    algorithm = ProbeAlgorithm()
    def reference(inner,*args):
        assert inner.lr==rate
        assert args[-1]=='R'
        raise RuntimeError('stop')
    monkeypatch.setattr(variants,'refine',reference)
    with pytest.raises(RuntimeError):
        policy.refine(algorithm,None,None,None,8,method)
    assert algorithm.lr==.2


@pytest.mark.parametrize('method',['D','R'])
def test_equal_work_and_incumbents(method):
    import jax
    jax.config.update('jax_enable_x64',True)
    algorithm,objective = ProbeAlgorithm(),ProbeObjective()
    candidates = np.linspace(.5,2.,128).reshape(64,2)
    merits = (candidates**2).sum(axis=1)
    best,loss,_ = policy.refine(algorithm,objective,candidates,merits,8,method)
    assert algorithm.lr==.2 and objective.eval_count==2560
    assert algorithm.refinement_evidence['steps']==24
    assert best.shape==(64,2) and np.all(loss<=merits)


def test_source_change_is_only_insertion(tmp_path):
    from lab.reset_age.mixed import source_text
    with zipfile.ZipFile(ZIP_PATH) as archive:
        original = archive.read('assets/rank4_compatible.py').decode()
    path = tmp_path/'source.py'
    path.write_text(original)
    for method in ('D','R'):
        inserted = '            from lab.gentle_refinement.policy import refine\n'+\
            f'            C, merits, fps = refine(self,obj,C,merits,cs,{method!r})\n'
        assert policy.source_text(original,method).replace(inserted,'')==source_text(original)
        algorithm = policy.load(path,method)
        assert algorithm.inner.lr==.2 and algorithm.inner.n_chains==16
        assert algorithm.inner.screen_diverse==64 and not algorithm.inner.screen_fp
    with pytest.raises(ValueError):
        policy.source_text(original,'unknown')


def panel():
    return {index:{lane:dict(assignment=case,loss=.1 if case['method']=='D' else .2)
        for lane,case in assignments(index).items()} for index in range(2,12)}


def test_endpoint_gates_average_all_repeats():
    rows = panel()
    assert gates.development(rows)['passed'] and gates.final(rows)['passed']
    rows[2]['a']['loss']=1.1
    assert not gates.development(rows)['passed'] and not gates.final(rows)['passed']
    assert not gates.development({})['passed'] and not gates.final({})['passed']
    for value in (None,float('nan'),float('inf')):
        rows = panel()
        rows[2]['a']['loss']=value
        assert not gates.development(rows)['passed']


def test_replicate_sensitivity_excludes_cherry_picking():
    rows = panel()
    rows[2]['a']['loss']=-1.
    rows[3]['b']['loss']=.8
    assert gates.final(rows)['repeat_sensitive']
    assert not gates.final(rows)['passed']


def mechanism():
    record = dict(finite=True,calls=24,points=1536,before={'same':True},
        seconds=10.,feasible=64,applied_perturbation=1e-15)
    row = dict(identity={'base':'same'},elapsed=40.,records=[copy.deepcopy(record) for _ in range(3)],
        noise=.001,response=.1)
    rows = {0:{'a':row,'b':copy.deepcopy(row)}}
    rows[0]['b']['response']=.05
    return rows


def test_mechanism_is_required():
    assert gates.mechanism(mechanism())['passed']
    for field,value in [('response',.09),('response',float('nan')),('elapsed',3601.)]:
        rows = mechanism()
        rows[0]['b'][field]=value
        assert not gates.mechanism(rows)['passed']
    for field,value in [('finite',False),('seconds',12.),('feasible',63),('points',1535),
                        ('applied_perturbation',0.)]:
        rows = mechanism()
        for record in rows[0]['b']['records']:
            record[field]=value
        assert not gates.mechanism(rows)['passed']
    rows = mechanism()
    rows[0]['a']['noise']=.1
    assert not gates.mechanism(rows)['passed']


def test_controller_stdlib_and_bounded_plan(tmp_path):
    result = subprocess.run([sys.executable,'-S','-c','import lab.gentle_refinement.coordinator'],
        capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/(PREFIX+'test')
    spec = prepare_plan(tmp_path,remote,'exp123-test','a'*64,prefix=PREFIX,
        experiment='EXP-123-gentle-refinement',module='lab.gentle_refinement.coordinator')
    assert spec.gpus==2 and spec.time_limit=='47:55:00'
    assert 'lab.gentle_refinement.coordinator' in (tmp_path/'job.sbatch').read_text()


def test_local_array_validator_rejects_corruption(tmp_path):
    from lab.public_reference.screen_audit import retain
    from lab.gentle_refinement.numerical_review import checked
    path = tmp_path/'arrays.npz'
    receipt = retain(path,dict(candidates=np.ones((2,3))))
    assert checked(path,receipt)['candidates'].shape==(2,3)
    receipt['sha256']='0'*64
    with pytest.raises(ValueError):
        checked(path,receipt)

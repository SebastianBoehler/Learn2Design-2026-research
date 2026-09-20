"""Allocation arithmetic, intervention state, gates and durable batch contracts."""
from pathlib import Path
import hashlib
import numpy as np
import pytest
from lab.probe_allocation import gates
from lab.probe_allocation.protocol import assignments,LIMIT
from lab.probe_allocation.variants import select,refine
from lab.probe_allocation.plan import prepare_plan


def test_schedule_budget_and_separate_seeds():
    rows = [assignments(index) for index in range(15)]
    assert sum(case['stop_seconds'] for row in rows for case in row.values())==77.5*3600
    assert 2*LIMIT+300<=96*3600
    assert rows[14]['a']['optimizer_seed']==rows[14]['b']['optimizer_seed']==130102
    assert rows[14]['a']['topology_seed']==401
    assert rows[10]['a']['method']=='R' and rows[10]['b']['method']=='C'
    assert all(case['topology_seed'] not in range(1000001,1000006) for row in rows for case in row.values())


def test_reference_branch_and_invalid_blocks():
    assert assignments(8,'reference')['b']['method']=='N'
    assert assignments(9,'reference')['a']['method']=='R'
    assert assignments(13,'reference')['a']['method']=='S'
    with pytest.raises(ValueError):
        assignments(15)


def test_selection_is_stable_and_rng_isolated():
    assert np.array_equal(select(np.zeros(64),'C'),np.arange(32))
    np.random.seed(99)
    expected = np.random.random()
    np.random.seed(99)
    chosen = select(np.zeros(64),'U')
    assert len(set(chosen))==32
    assert np.random.random()==expected
    assert np.array_equal(chosen,select(np.arange(64),'U'))


class ProbeObjective:
    eval_count = 1024
    time_elapsed = 1.
    budget_exceeded = False


class ProbeAlgorithm:
    b1,b2,lr,grad_clip,eps = .9,.999,.2,1.,1e-8

    @staticmethod
    def _chunked_vg_aux(objective,current,chunk):
        objective.eval_count += len(current)
        objective.time_elapsed += 1
        values = np.asarray(current)
        return (values**2).sum(axis=1),2*current,np.ones(len(values),dtype=bool),np.zeros(len(values))


@pytest.mark.parametrize('method,steps',[('R',24),('C',36),('U',36)])
def test_refinement_equal_work_state_and_retention(method,steps):
    import jax
    jax.config.update('jax_enable_x64',True)
    algorithm,objective = ProbeAlgorithm(),ProbeObjective()
    starts = np.linspace(.5,2.,128).reshape(64,2)
    best,merit,_ = refine(algorithm,objective,starts,(starts**2).sum(axis=1),8,method)
    evidence = algorithm.refinement_evidence
    assert objective.eval_count==2560 and evidence['evaluated_points']==1536
    assert evidence['steps']==steps and best.shape==(64,2)
    assert np.all(merit<=(starts**2).sum(axis=1))
    if method!='R':
        assert evidence['rung']['age']==12 and len(evidence['selected'])==32


def test_missing_and_large_harm_fail_mean_gate():
    assert not gates.passed([None,-1.],-.02)
    assert not gates.passed([.2,-1.],-.02)
    assert gates.passed([.01,-.10],-.02)
    with pytest.raises(ValueError):
        gates.mean([None])


def test_promotion_requires_repeat_and_leave_one_out():
    rows = {index:{'a':{'assignment':{'method':'C'},'loss':.1},
                   'b':{'assignment':{'method':'R'},'loss':.2}}
            for index in (8,10,12,13,14)}
    assert gates.promotion(rows)
    rows[14]['a']['loss']=.3
    assert not gates.promotion(rows)


def test_plan_is_bounded_and_cluster_owned(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp121-probe-allocation-test')
    spec = prepare_plan(tmp_path,remote,'exp121-test','a'*64)
    batch = (tmp_path/'job.sbatch').read_bytes()
    assert spec.gpus==2 and spec.time_limit=='47:55:00'
    assert hashlib.sha256(batch).hexdigest()==spec.script_sha256
    assert b'lab.probe_allocation.coordinator' in batch
    assert b'#SBATCH --gpus=2' in batch and b'--account=gehler' in batch
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path,remote,'exp121-test','a'*64)


def test_reference_gate_uses_each_own_paired_repeat():
    rows = {}
    for index in (8,9,10,11):
        cases = assignments(index,'reference')
        rows[index] = {lane:dict(assignment=case,loss=(.3 if case['method']=='R' else .2))
                       for lane,case in cases.items()}
    for index in (9,11):
        for row in rows[index].values():
            if row['assignment']['method']=='R':
                row['loss']=0.
    assert not gates.development(rows,'reference')


def test_short_gate_requires_selection_beyond_random():
    rows = {index:{lane:dict(assignment=case,loss={'R':.3,'C':.2,'U':.2}[case['method']])
                  for lane,case in assignments(index).items()} for index in (3,4,5)}
    assert not gates.short(rows)
    for row in rows.values():
        for entry in row.values():
            if entry['assignment']['method']=='U':
                entry['loss']=.25
    assert gates.short(rows)

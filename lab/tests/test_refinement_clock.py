"""Frozen schedule, interaction, telemetry, and repeat-aware admission contracts."""
import copy
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile
import numpy as np
import pytest
from lab.refinement_clock import gates
from lab.refinement_clock.protocol import assignments,BLOCKS,LIMIT,ZIP_PATH,PREFIX
from lab.refinement_clock.policy import source_text,load
from lab.probe_allocation.plan import prepare_plan


def test_fixed_budget_and_seed_separation():
    cases = [case for index in range(BLOCKS) for case in assignments(index).values()]
    assert sum(case['stop_seconds'] for case in cases)==88*3600+2400
    assert 2*LIMIT+300<=96*3600
    assert {case['topology_seed'] for case in cases}=={402,405,406,407}
    assert all(case['optimizer_seed']==case['proposal_seed'] for case in cases)
    assert assignments(12)['a']['optimizer_seed']==150103
    with pytest.raises(ValueError):
        assignments(BLOCKS)


def test_native_refinement_changes_only_correction_clock(tmp_path):
    from lab.reset_age.mixed import source_text as mixed
    with zipfile.ZipFile(ZIP_PATH) as archive:
        original=archive.read('assets/rank4_compatible.py').decode()
    generated=source_text(original)
    expected=mixed(original).replace(
        'from lab.reset_age.mixed import MixedCorrectionAge as CorrectionAge',
        'from lab.reset_age.state import CorrectionAge').replace('corrected=True','corrected=False')
    insertion='            from lab.probe_allocation.variants import refine\n'+"            C, merits, fps = refine(self,obj,C,merits,cs,'R')\n"
    assert generated.replace(insertion,'')==expected
    path=tmp_path/'native.py';path.write_text(original)
    candidate=load(path,'F');reference=load(path,'R')
    assert candidate.module.source_fork['correction_age_enabled'] is False
    assert candidate.inner.lr==reference.inner.lr==.2
    assert candidate.inner.n_chains==reference.inner.n_chains==16


def panel(candidate=.1,control=.2):
    return {index:{lane:dict(assignment=case,loss=candidate if case['method']=='F' else control)
        for lane,case in assignments(index).items()} for index in range(BLOCKS)}


def test_complete_mean_gates_and_no_best_repeat_selection():
    rows=panel()
    assert gates.development(rows)['passed'] and gates.final(rows)['passed']
    rows[6]['a']['loss']=1.1
    assert not gates.development(rows)['passed']
    assert not gates.final(rows)['passed']


def test_missing_negative_and_variance_gates():
    rows=panel()
    rows[4]['a']['loss']=None
    assert not gates.development(rows)['passed']
    rows=panel();rows[3]['b']['loss']=.2
    assert not gates.final(rows)['passed']
    rows=panel(candidate=.3)
    assert not gates.development(rows)['passed']
    assert not gates.final({})['passed']


def test_candidate_repeats_are_averaged_per_topology():
    rows=panel()
    rows[4]['a']['loss']=.05
    rows[6]['a']['loss']=.10
    rows[8]['a']['loss']=.15
    result=gates.contrasts(rows,(405,406))
    assert result['candidate_means'][0]==pytest.approx(.1)
    assert result['candidate_spreads'][0]==pytest.approx(.1)


def test_gate_is_stdlib_only():
    result=subprocess.run([sys.executable,'-S','-c','import lab.refinement_clock.coordinator'],
        capture_output=True,text=True)
    assert result.returncode==0,result.stderr


def test_exact_two_gpu_plan(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design')/(PREFIX+'test')
    spec=prepare_plan(tmp_path,remote,'exp122-test','a'*64,prefix=PREFIX,
        experiment='EXP-122-refinement-clock',module='lab.refinement_clock.coordinator')
    batch=(tmp_path/'job.sbatch').read_bytes()
    assert spec.gpus==2 and spec.time_limit=='47:55:00'
    assert hashlib.sha256(batch).hexdigest()==spec.script_sha256
    assert b'lab.refinement_clock.coordinator' in batch


def test_gradient_instrumentation_captures_only_first_two_calls(tmp_path):
    from lab.refinement_clock.telemetry import install
    class Inner:
        @staticmethod
        def _chunked_vg_aux(obj,candidates,chunk):
            return np.ones(2),np.ones((2,3)),np.ones(2,dtype=bool),np.zeros(2)
    class Wrapper:
        inner=Inner()
    class Objective:
        eval_count=2
        time_elapsed=1.
    row={};algorithm=Wrapper()
    install(algorithm,tmp_path/'result.json',row)
    for index in range(3):
        Inner._chunked_vg_aux(Objective(),np.ones((2,3)),8)
    assert len(row['gradient_prefix'])==2
    assert row['gradient_prefix'][0]['arrays']['gradients']['shape']==[2,3]


def test_mechanism_rejects_work_input_or_overhead_changes():
    entry=dict(identity={'base':'same'},initial_screen={'x':'same'},
        refinement=dict(seconds=10.,evaluated_points=1536,steps=24,chunk_size=8,before={'x':'same'}),
        gradient_prefix=[{'arrays':dict(candidates='same',gradients='same',losses='same')}]*2)
    rows={index:{lane:copy.deepcopy(entry) for lane in ('a','b')} for index in (0,1)}
    assert gates.mechanism(rows)['passed']
    rows[1]['a']['refinement']['seconds']=20.
    assert not gates.mechanism(rows)['passed']
    rows[1]['a']['refinement']['seconds']=10.
    rows[0]['a']['refinement']['evaluated_points']=1535
    assert not gates.mechanism(rows)['passed']

"""Continuation is conditional, complete-budget, and calendar bounded."""
from pathlib import Path
import pytest
from lab.stalled_chains.deploy import science_plan
from lab.stalled_chains.overnight import select_followup, PILOT_SOURCE
from lab.stalled_chains.overnight_deploy import after_pilot
from lab.stalled_chains.worker import assignment


def pilot():
    rows=[]
    for i in range(6):
        case=assignment(i)
        rows.append(dict(status='success', method=case['method'], assignment=case,
            identity=dict(base_hash=str(case['topology_seed'])),
            loss={'P': .13, 'N': .12, 'S': .11}[case['method']],
            screen_audit=dict(screens=[dict(arrays=dict(candidates={'sha256':'same'}))],
                              selected_starts=dict(arrays={'sha256':'same'})),
            intervention=dict(applied=case['method']=='P', seconds=901),
            followup=[dict(seconds=1770)]))
    return rows


def test_allows_small_early_loss_but_never_inactivity_harm_or_shortened_pair():
    rows=pilot()
    assert select_followup(rows, 8.5*3600)['run']
    assert not select_followup(rows, 8*3600)['run']
    rows[1]['loss']=.5
    assert not select_followup(rows, 8.5*3600)['run']
    rows=pilot()
    for row in rows:row['intervention']['applied']=False
    assert not select_followup(rows, 8.5*3600)['run']


def test_selects_by_activation_not_better_score():
    rows=pilot()
    rows[4]['loss']=-.3  # bigger win on408; still select402if active
    assert select_followup(rows, 8.5*3600)['topology']==402
    rows[1]['intervention']['applied']=False
    assert select_followup(rows, 8.5*3600)['topology']==408


def test_full_pair_deadline_and_exact_predecessor(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/overnight-test')
    spec=science_plan(tmp_path/'science', remote, 'overnight-test', 'a'*64,
                      '/usr/bin/python3', overnight=True)
    assert spec.time_limit=='08:30:00' and spec.gpus==1
    raw=(tmp_path/'science/job.sbatch').read_text()
    assert '#SBATCH --deadline=2026-09-21T03:00:00' in raw
    assert '#SBATCH --kill-on-invalid-dep=yes' in raw
    assert 'lab.stalled_chains.overnight' in raw
    wrong=dict(job_id='999', source_sha256=PILOT_SOURCE)
    with pytest.raises(ValueError):after_pilot(tmp_path/'science', spec, wrong)

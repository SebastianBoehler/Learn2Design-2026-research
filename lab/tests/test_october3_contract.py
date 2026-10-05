"""Schedule arithmetic, paired scientific cells and immutable admission controls."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import pytest

from lab.october3_campaign import contract as c,controls as d
from lab.october3_campaign.prepare import build_plan
from lab.october3_campaign import submit
from lab.tests.slurm_fixtures import FakeScheduler,slurm_spec
from lab.campaigns.slurm_controller import DuplicateSubmission

@pytest.fixture
def plan():
    panels=[[dict(case='L'+str(i+1) if w==0 else f'W{w+1}L{i+1}',
        base_hash=str(w*4+i).zfill(64),topology_seed=w*4+i,
        optimizer_seed=303001+w*100+i,repeat_optimizer_seed=403001+w*100+i,
        entry_eval_count=0) for i in range(4)] for w in range(4)]
    qualification=dict(case='known-F2',base_hash='d'*64,topology_seed=1759889150,optimizer_seed=100100)
    return build_plan(panels,dict(c.PACKAGES),qualification)


def test_complete_wave_arithmetic_and_outcome_blind_pairing(plan):
    c.validate_plan(plan)
    caps=[lane['allocation_seconds'] for w in plan['waves'].values() for lane in w['slots'].values()]
    assert sum(caps)+4*240==1120560
    science=[r for r in plan['assignments'].values() if not r['qualification']]
    assert len(science)==64 and sum(r['stop_seconds'] for r in science)==256*3600
    assert len({r['topology_seed'] for r in science})==16
    for slot in c.SLOTS:
        assert {w['slots'][slot]['role'] for w in plan['waves'].values()}=={'N','SG','NP','R'}


@pytest.mark.parametrize('change',[
    lambda p:p['resources'].update(max_concurrent_gpus=5),
    lambda p:p['resources'].update(max_allocated_gpu_seconds=1120561),
    lambda p:p.update(finish_by='2026-10-08T23:59:59+02:00'),
    lambda p:p['waves']['W2'].update(previous=None),
    lambda p:p['waves']['W1']['slots']['P0'].update(allocation_seconds=69599),
    lambda p:p['assignments']['W1-P0-L1-N'].update(stop_seconds=14399),
    lambda p:p['assignments']['W1-P0-L1-N'].update(optimizer_seed=999),
    lambda p:p['assignments']['W1-P3-L1-N'].update(optimizer_seed=999),
])
def test_schedule_changes_fail_closed(plan,change):
    change(plan)
    with pytest.raises(ValueError):
        c.validate_plan(plan)


def test_rendered_slurm_boundaries(plan):
    for kind in c.KINDS:
        spec=d.draft(kind,'a'*64,plan)
        batch=d.render_batch(spec,kind,plan)
        replace(spec,script_sha256=hashlib.sha256(batch).hexdigest()).validate()
        assert b'#SBATCH --no-requeue' in batch
        if kind.endswith('-manager'):
            assert spec.gpus==0 and spec.time_limit=='48:00:00'
            assert b'#SBATCH --begin=' in batch
        else:
            assert spec.gpus==1 and b'#SBATCH --exclude=galvani-cn213' in batch
            assert b'#SBATCH --deadline=' in batch
        if kind.endswith('-infra'):
            assert b'--gpu-bind=none' in batch


@pytest.fixture
def admission(tmp_path,monkeypatch):
    batch=b'#!/bin/bash\nexit 0\n'
    spec=slurm_spec(tmp_path,batch)
    directory=spec.campaign_dir
    (directory/'logs').mkdir(parents=True,mode=0o700)
    (directory/'control').mkdir(mode=0o700)
    (directory/'control/job.sbatch').write_bytes(batch)
    scheduler=FakeScheduler(spec.result_path)
    monkeypatch.setenv('WORK',str(tmp_path))
    monkeypatch.setattr(submit,'location',lambda kind:Path('campaign'))
    return tmp_path,spec,scheduler


def test_admission_reuses_held_submit_and_preserves_immutable_identity(admission):
    root,spec,scheduler=admission
    assert submit.admit(root,'own',{'own':spec},scheduler=scheduler)=='417'
    assert scheduler.submissions==1 and scheduler.released==['417']
    assert json.loads((spec.campaign_dir/'identity.json').read_text())==spec.identity('417')
    assert not (spec.campaign_dir/'terminal.json').exists()
    with pytest.raises((DuplicateSubmission,FileExistsError)):
        submit.admit(root,'own',{'own':spec},scheduler=scheduler)
    assert scheduler.submissions==1


def test_post_release_persistence_failure_recovers_without_sbatch(admission,monkeypatch):
    root,spec,scheduler=admission
    original=submit.save
    calls=[]
    def save(path,row):
        if path.name=='accepted.json':
            calls.append(path)
            if len(calls)==1:
                raise OSError('temporary accepted receipt failure')
        original(path,row)
    monkeypatch.setattr(submit,'save',save)
    release=scheduler.release
    def released(job):
        release(job)
        scheduler.job=replace(scheduler.job,held=False,state='RUNNING')
    scheduler.release=released
    assert submit.admit(root,'own',{'own':spec},scheduler=scheduler)=='417'
    assert scheduler.submissions==1 and scheduler.released==['417'] and len(calls)==2
    assert (spec.campaign_dir/'admission-error.json').exists()


def test_lost_release_ack_recovers_same_running_job(admission):
    root,spec,scheduler=admission
    def release(job):
        scheduler.released.append(job)
        scheduler.job=replace(scheduler.job,held=False,state='RUNNING')
        raise OSError('release acknowledgement lost')
    scheduler.release=release
    assert submit.admit(root,'own',{'own':spec},scheduler=scheduler)=='417'
    assert scheduler.submissions==1 and scheduler.released==['417']

"""Allocated zero-GPU bootstrap, delayed infrastructure and isolated dispatch errors."""
from dataclasses import replace
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.remote_tasks import RemoteTaskSpec
from lab.final_round_campaign import manager, deployment as d
from lab.final_round_campaign.preparation import build_plan
from lab.final_round_campaign.package import N_SHA256


@pytest.fixture
def campaign(tmp_path):
    plan = build_plan({m:dict(zip_sha256=N_SHA256 if m=='N' else m.lower().ljust(64,'0'))
                       for m in d.METHODS})
    source='a'*64
    specs={kind:replace(d.draft(kind,source,plan),script_sha256='b'*64) for kind in d.KINDS}
    save(tmp_path/'manager/identity.json',specs['manager'].identity('999'))
    env=dict(SLURM_JOB_ID='999',SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='1',
        SLURM_MEM_PER_NODE='4096',CUDA_VISIBLE_DEVICES='')
    clock=[manager.epoch('2026-10-01T08:00:00+00:00')]
    calls=[]
    def outcome(kind,status='success'):
        spec=specs[kind]
        row=dict(schema='learn2design.slurm-controller-outcome.v1',status=status,
            task_id=spec.task_id,submission_nonce=spec.submission_nonce,
            source_sha256=source,script_sha256=spec.script_sha256,cluster=spec.cluster,
            user=spec.user,experiment=spec.experiment)
        if status=='success':
            row.update(job_id=str(100+d.KINDS.index(kind)),state='COMPLETED',exit_code='0:0',
                       result_sha256='c'*64)
        save(tmp_path/d.location(kind)/'outcome.json',row)
    def dispatched(kind):
        save(tmp_path/'dispatch/lanes'/(kind+'-dispatched.json'),dict(source_sha256=source,
            task_id=specs[kind].task_id,status='starting',pid=100+d.KINDS.index(kind)))
    def dispatcher(root,phase,**kwargs):
        calls.append(phase)
        if phase=='infra':
            outcome('infra')
        else:
            for lane in d.LANES:
                dispatched(lane)
                outcome(lane)
    def sleep(seconds):
        clock[0]+=seconds
    return SimpleNamespace(root=tmp_path,plan=plan,source=source,specs=specs,env=env,
        clock=clock,calls=calls,outcome=outcome,dispatched=dispatched,
        dispatcher=dispatcher,sleep=sleep)


def run(c,dispatcher=None,sleep=None):
    return manager.execute(c.root,control_loader=lambda root:(dict(source_sha256=c.source),c.plan,c.specs),
        dispatcher=c.dispatcher if dispatcher is None else dispatcher,submit=lambda *args:None,
        wall=lambda:c.clock[0],sleep=c.sleep if sleep is None else sleep,env=c.env,user='gfh527')


def test_bootstrap_and_success_without_ssh_or_sibling_qualification(campaign):
    row=run(campaign)
    assert campaign.calls==['infra','lanes']
    assert row['failed_lanes']==[] and row['objective_evaluations']==0
    assert row['status']=='all_controllers_terminal'
    assert (campaign.root/'manager/driver/complete.json').exists()


def test_queued_infrastructure_stays_inside_manager_until_terminal(campaign):
    c=campaign
    def dispatcher(root,phase,**kwargs):
        if phase=='infra':
            c.calls.append('infra')
        else:
            assert c.clock[0]>=manager.epoch('2026-10-01T08:01:00+00:00')
            c.dispatcher(root,phase,**kwargs)
    def sleep(seconds):
        c.sleep(seconds)
        if c.clock[0]>=manager.epoch('2026-10-01T08:01:00+00:00'):
            c.outcome('infra')
    row=run(c,dispatcher=dispatcher,sleep=sleep)
    assert row['failed_lanes']==[] and c.calls==['infra','lanes']


def test_failed_infrastructure_never_dispatches_gpu_science(campaign):
    def dispatcher(root,phase,**kwargs):
        campaign.calls.append(phase)
        assert phase=='infra'
        campaign.outcome('infra','failed')
    with pytest.raises(RuntimeError,match='infrastructure controller failed'):
        run(campaign,dispatcher=dispatcher)
    assert campaign.calls==['infra']
    assert (campaign.root/'manager/driver/failed.json').exists()


def test_partial_dispatch_failure_preserves_other_controller_lifetimes(campaign):
    c=campaign
    def dispatcher(root,phase,**kwargs):
        if phase=='infra':
            c.outcome('infra')
            return
        for lane in ('N','B','R2'):
            c.dispatched(lane)
        raise RuntimeError('SG controller start failed')
    def sleep(seconds):
        c.sleep(seconds)
        for lane in ('N','B','R2'):
            c.outcome(lane)
    row=run(c,dispatcher=dispatcher,sleep=sleep)
    assert set(row['outcomes'])=={'N','B','R2'}
    assert row['failed_lanes']==['SG'] and row['missing_dispatch_lanes']==['SG']
    assert row['dispatch_error']=='RuntimeError: SG controller start failed'
    assert (c.root/'manager/driver/partial-dispatch-failure.json').exists()
    assert (c.root/'manager/driver/complete.json').exists()


def test_one_failed_terminal_lane_does_not_hide_other_successes(campaign):
    def dispatcher(root,phase,**kwargs):
        campaign.dispatcher(root,phase,**kwargs)
        if phase=='lanes':
            campaign.outcome('SG','failed')
    row=run(campaign,dispatcher=dispatcher)
    assert row['failed_lanes']==['SG']
    assert all(row['outcomes'][lane]['status']=='success' for lane in ('N','B','R2'))


@pytest.mark.parametrize('change',[
    dict(SLURM_JOB_GPUS='0'),dict(SLURM_CPUS_PER_TASK='4'),dict(SLURM_MEM_PER_NODE='8192'),
    dict(SLURM_NTASKS='2'),dict(SLURM_JOB_ID='other'),dict(SLURM_CLUSTER_NAME='ferranti'),
])
def test_manager_zero_gpu_exact_resource_and_identity_bounds(campaign,change):
    campaign.env.update(change)
    with pytest.raises(ValueError,match='zero-GPU manager allocation'):
        run(campaign)
    assert not campaign.calls


def test_late_manager_bootstrap_starts_nothing(campaign):
    campaign.clock[0]=manager.epoch(campaign.plan['schedule']['allocation_latest_start'])
    with pytest.raises(TimeoutError,match='admission window'):
        run(campaign)
    assert not campaign.calls


def test_nonterminal_outcome_does_not_end_controller_supervision(campaign):
    c=campaign
    c.outcome('infra','running')
    sleeps=[]
    def sleep(seconds):
        sleeps.append(seconds)
        c.sleep(seconds)
        c.outcome('infra')
    rows=manager.wait_outcomes(c.root,('infra',),c.clock[0]+60,
        wall=lambda:c.clock[0],sleep=sleep)
    assert sleeps and rows['infra']['status']=='success'


def test_empty_mask_is_removed_from_actual_child_controller_environment(tmp_path,monkeypatch):
    task=RemoteTaskSpec(task_id='test-mask',command=(sys.executable,'-c',
        'import os; assert "CUDA_VISIBLE_DEVICES" not in os.environ'),
        cwd=str(tmp_path),env={},result_path=str(tmp_path/'result.json'),deadline_seconds=30)
    monkeypatch.setenv('CUDA_VISIBLE_DEVICES','')
    def submit(root,clean):
        assert clean.command[:3]==('/usr/bin/env','-u','CUDA_VISIBLE_DEVICES')
        assert task.command[0]==sys.executable
        subprocess.run(clean.command,check=True,env=os.environ|dict(clean.env),timeout=10)
        return SimpleNamespace(status='starting')
    monkeypatch.setattr(manager,'submit_task',submit)
    assert manager.submit_controller(tmp_path,task).status=='starting'
    assert os.environ['CUDA_VISIBLE_DEVICES']==''


def test_invalid_dispatch_receipt_does_not_adopt_wrong_task_or_stop_siblings(campaign):
    c=campaign
    def dispatcher(root,phase,**kwargs):
        c.dispatcher(root,phase,**kwargs)
        if phase=='lanes':
            save(c.root/'dispatch/lanes/SG-dispatched.json',dict(source_sha256='foreign',
                task_id='other-task',status='starting'))
    row=run(c,dispatcher=dispatcher)
    assert set(row['outcomes'])=={'N','B','R2'}
    assert row['failed_lanes']==['SG']
    assert 'SG' in row['invalid_dispatch_bindings']


def test_final_outcome_cannot_be_attributed_to_a_different_source(campaign):
    c=campaign
    def dispatcher(root,phase,**kwargs):
        c.dispatcher(root,phase,**kwargs)
        if phase=='lanes':
            path=c.root/d.location('SG')/'outcome.json'
            row=manager.read(path)
            row['source_sha256']='wrong'
            save(path,row)
    with pytest.raises(ValueError,match='controller outcome binding differs'):
        run(c,dispatcher=dispatcher)
    assert (c.root/'manager/driver/failed.json').exists()


def test_manager_repeat_invocation_never_redispatches(campaign):
    run(campaign)
    before=list(campaign.calls)
    with pytest.raises(FileExistsError,match='already contains evidence'):
        run(campaign)
    assert campaign.calls==before

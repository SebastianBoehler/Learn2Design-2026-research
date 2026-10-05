"""Producer/driver/manager seams, full-horizon admission and failure isolation."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.october3_campaign import driver,manager,contract as c,controls as d
from lab.tests.test_october3_contract import plan


@pytest.fixture
def campaign(tmp_path,plan):
    source='a'*64
    specs={kind:d.draft(kind,source,plan) for kind in c.KINDS}
    for index,kind in enumerate(c.KINDS):
        save(tmp_path/c.location(kind)/'identity.json',specs[kind].identity(str(100+index)))
    for name,row in plan['assignments'].items():
        save(tmp_path/f'assignments/{name}.json',row)
    for wave in c.WAVES:
        save(tmp_path/c.location(wave+'-infra')/'qualification.json',dict(status='validated',source_sha256=source))
    return SimpleNamespace(root=tmp_path,plan=plan,source=source,specs=specs,calls=[],
        loader=lambda root:(dict(source_sha256=source),plan,specs))


def gpu(campaign,wave,slot,fail=None,wall=None):
    kind=wave+'-'+slot
    job=str(100+c.KINDS.index(kind))
    env=dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID=job,SLURM_JOB_GPUS='2')
    def runner(commands,*args):
        argv,out,err=commands[0]
        name=Path(argv[argv.index('--assignment')+1]).stem
        row=campaign.plan['assignments'][name]
        validation='validation.py' in ' '.join(argv)
        campaign.calls.append((kind,name,validation))
        if fail is not None and fail(name,validation):
            raise RuntimeError('stage failure')
        err.write_text('')
        if validation:
            save(out,dict(status='validated',arm=name,method=row['method'],source_sha256=campaign.source,
                job_id=job,zip_sha256=row['package_sha256'],qualification=row['qualification'],
                runtime_compatibility_sha256='c'*64))
        else:
            assert '--gpu-bind=none' in argv and '-I' in argv and '-B' in argv
            (campaign.root/f'results/{name}').mkdir(parents=True)
            out.write_text('')
    driver.execute(campaign.root,wave,slot,control_loader=campaign.loader,runner=runner,
        wall=wall or (lambda:c.epoch('2026-10-03T02:10:00+02:00')),mono=lambda:0,env=env,user='gfh527')


@pytest.mark.parametrize('wave,slot',[(w,s) for w in c.WAVES for s in c.SLOTS])
def test_each_frozen_lane_executes_own_complete_sequence(campaign,wave,slot):
    gpu(campaign,wave,slot)
    calls=[name for _,name,validation in campaign.calls if not validation]
    assert calls==campaign.plan['waves'][wave]['slots'][slot]['sequence']
    assert (campaign.root/c.location(wave+'-'+slot)/'driver/complete.json').exists()


def test_failed_qualification_blocks_science_and_keeps_siblings_independent(campaign):
    with pytest.raises(RuntimeError,match='stage failure'):
        gpu(campaign,'W1','P1',fail=lambda name,val:val)
    assert len(campaign.calls)==2
    gpu(campaign,'W1','P0')
    assert (campaign.root/c.location('W1-P0')/'driver/complete.json').exists()


def test_late_allocation_never_dispatches_partial_horizon(campaign):
    bound=campaign.plan['waves']['W4']['slots']['P2']['latest_start']
    with pytest.raises(TimeoutError,match='cutoff'):
        gpu(campaign,'W4','P2',wall=lambda:c.epoch(bound)+1)
    assert campaign.calls==[]


def cpu(campaign,monkeypatch,*,ambiguous=False,bad=False,previous=False):
    wave='W2' if previous else 'W1'
    kind=wave+'-manager'
    env=dict(SLURM_JOB_ID=str(100+c.KINDS.index(kind)),SLURM_CLUSTER_NAME='galvani',
        SLURM_JOB_ACCOUNT='gehler',SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',
        SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    observed=[]
    def submit(root,kind,specs):
        campaign.calls.append(kind)
        if ambiguous and kind==wave+'-P0':
            save(root/c.location(kind)/'attempt.json',dict(submission_nonce=specs[kind].submission_nonce))
            raise OSError('ack lost after release')
    def observer(root,kind,specs):
        observed.append(kind)
        row=dict(status='failed' if bad and kind==wave+'-P0' else 'success')
        if not kind.endswith('-infra'):
            save(root/c.location(kind)/'driver/complete.json',dict(status='validated',source_sha256=campaign.source))
        return row
    monkeypatch.setattr(manager,'qualify',lambda *args:None)
    def verified(root,kind,spec,row):
        if row['status']!='success':
            raise ValueError('own terminal failed')
    monkeypatch.setattr(manager,'verified_terminal',verified)
    row=manager.execute(campaign.root,wave,control_loader=campaign.loader,submit=submit,
        observer=observer,env=env,user='gfh527',wall=lambda:c.epoch('2026-10-03T02:10:00+02:00'),
        sleep=lambda seconds:(_ for _ in ()).throw(AssertionError('unexpected wait')))
    return row,observed


def test_cpu_manager_settles_infra_before_any_science(campaign,monkeypatch):
    # The real held-submit controller creates result_path.parent before release.
    (campaign.root/c.location('W1-manager')/'driver').mkdir(mode=0o700)
    row,observed=cpu(campaign,monkeypatch)
    assert campaign.calls==['W1-infra','W1-P0','W1-P1','W1-P2','W1-P3']
    assert observed[0]=='W1-infra' and set(observed[1:])==set(campaign.calls[1:])
    assert row['status']=='validated'


def test_cpu_manager_rejects_existing_execution_evidence(campaign,monkeypatch):
    save(campaign.root/c.location('W1-manager')/'driver/started.json',dict(at=1))
    with pytest.raises(FileExistsError,match='execution evidence'):
        cpu(campaign,monkeypatch)
    assert campaign.calls==[]


def test_ambiguous_released_lane_is_supervised_and_resolved(campaign,monkeypatch):
    row,observed=cpu(campaign,monkeypatch,ambiguous=True)
    assert 'W1-P0' in observed and row['failed_lanes']==[]
    state=campaign.root/c.location('W1-manager')/'driver'
    assert (state/'W1-P0.dispatch-failed.json').exists()
    assert json.loads((state/'complete.json').read_text())['status']=='validated'


def test_failed_lane_still_settles_all_healthy_siblings(campaign,monkeypatch):
    with pytest.raises(RuntimeError,match='incomplete'):
        cpu(campaign,monkeypatch,bad=True)
    complete=json.loads((campaign.root/c.location('W1-manager')/'driver/complete.json').read_text())
    assert complete['failed_lanes']==['W1-P0']
    assert all((campaign.root/c.location('W1-'+s)/'driver/complete.json').exists() for s in c.SLOTS)


def test_failed_predecessor_denies_successor_gpu_admission(campaign,monkeypatch):
    save(campaign.root/c.location('W1-manager')/'driver/failed.json',dict(status='failed'))
    with pytest.raises(RuntimeError,match='previous wave failed'):
        cpu(campaign,monkeypatch,previous=True)
    assert campaign.calls==[]

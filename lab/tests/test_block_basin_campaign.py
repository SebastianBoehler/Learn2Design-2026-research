"""Bounded independent admission and qualification-before-science safeguards."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import pytest
from lab.campaigns.durable_json import write_json_durable as save
from lab.block_basin_campaign import contract as c, controls as d, driver, manager
from lab.block_basin_campaign.prepare import build_plan


@pytest.fixture
def plan():
    cases=[dict(case=f'PBS-{i}',base_hash=str(i).zfill(64),topology_seed=i,
                optimizer_seed=303001+i,entry_eval_count=0) for i in range(2)]
    return build_plan(dict(cases=cases,qualification=dict(case='Q',base_hash='d'*64,
                           topology_seed=11,optimizer_seed=22)),'f'*64)


def test_separate_gpu_reservation_and_full_horizons(plan):
    c.validate_plan(plan)
    rows=list(plan['assignments'].values())
    assert sum(r['stop_seconds'] for r in rows if not r['qualification'])==28800
    assert c.GPU_SECONDS==36240 and c.LANE_SECONDS==36000
    assert c.epoch(c.SCIENCE_FINISH)-c.epoch(c.LATEST)==36000
    for kind in c.KINDS:
        spec=d.draft(kind,'a'*64,plan)
        batch=d.render_batch(spec,kind,plan)
        assert spec.experiment=='PBS-20261004'
        assert 'october3b' not in str(spec.campaign_dir)
        assert b'#SBATCH --no-requeue' in batch
        if kind.endswith('manager'):
            assert spec.gpus==0 and spec.time_limit=='11:00:00'
        else:
            assert spec.gpus==1
            expected=b'2026-10-04T22:15:00' if kind.endswith('infra') else b'2026-10-05T08:15:00'
            assert b'#SBATCH --deadline='+expected in batch
        if kind.endswith('infra'):
            assert b'--gpu-bind=none' in batch


@pytest.mark.parametrize('mutation',[
    lambda p:p['resources'].update(max_concurrent_gpus=2),
    lambda p:p['resources'].update(max_allocated_gpu_seconds=36241),
    lambda p:p['assignments']['PBS-S1'].update(stop_seconds=14399),
    lambda p:p['assignments']['PBS-Q'].update(qualification=False),
    lambda p:p['waves']['W1'].update(previous='old'),
    lambda p:p['waves']['W1']['slots']['P0'].update(latest_start='2026-10-04T00:36:00+02:00'),
    lambda p:p['assignments']['PBS-S1'].update(optimizer_seed=9),
])
def test_plan_cannot_silently_expand_or_shorten(plan,mutation):
    mutation(plan)
    with pytest.raises(ValueError):
        c.validate_plan(plan)


@pytest.fixture
def campaign(tmp_path,plan):
    source='a'*64
    specs={kind:d.draft(kind,source,plan) for kind in c.KINDS}
    for index,kind in enumerate(c.KINDS):
        save(tmp_path/c.location(kind)/'identity.json',specs[kind].identity(str(100+index)))
    for name,row in plan['assignments'].items():
        save(tmp_path/f'assignments/{name}.json',row)
    save(tmp_path/c.location('W1-infra')/'qualification.json',dict(status='validated',source_sha256=source))
    return SimpleNamespace(root=tmp_path,plan=plan,source=source,specs=specs,calls=[],
        loader=lambda root:(dict(source_sha256=source),plan,specs))


def gpu(campaign,*,fail_qualification=False,late=False):
    env=dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID='102',SLURM_JOB_GPUS='2')
    def runner(commands,*args):
        argv,out,err=commands[0]
        name=Path(argv[argv.index('--assignment')+1]).stem
        row=campaign.plan['assignments'][name]
        validation=any(s.endswith('block_basin_validation.py') for s in argv)
        campaign.calls.append((name,validation))
        if validation and row['qualification'] and fail_qualification:
            raise ValueError('declared mechanism did not execute')
        err.write_text('')
        if validation:
            save(out,dict(status='validated',arm=name,method='PBS',source_sha256=campaign.source,
                job_id='102',zip_sha256=row['package_sha256'],qualification=row['qualification'],
                runtime_compatibility_sha256='c'*64))
        else:
            assert '--gpu-bind=none' in argv
            assert any(s.endswith('final_round_campaign/worker.py') for s in argv)
            (campaign.root/f'results/{name}').mkdir(parents=True)
            out.write_text('')
    driver.execute(campaign.root,'W1','P0',control_loader=campaign.loader,runner=runner,
        wall=lambda:c.epoch(c.LATEST)+(1 if late else -3600),mono=lambda:0,env=env,user='gfh527')


def test_sequence_runs_one_qualification_then_two_full_arms(campaign):
    gpu(campaign)
    assert [name for name,val in campaign.calls if not val]==['PBS-Q','PBS-S1','PBS-S2']
    assert (campaign.root/c.location('W1-P0')/'driver/complete.json').exists()


def test_failed_mechanism_qualification_denies_all_science(campaign):
    with pytest.raises(ValueError,match='mechanism'):
        gpu(campaign,fail_qualification=True)
    assert campaign.calls==[('PBS-Q',False),('PBS-Q',True)]
    assert not (campaign.root/'results/PBS-S1').exists()


def test_late_gpu_allocation_never_runs_a_truncated_arm(campaign):
    with pytest.raises(TimeoutError,match='cutoff'):
        gpu(campaign,late=True)
    assert campaign.calls==[]


def test_stage_with_insufficient_remaining_wall_time_dispatches_nothing(campaign):
    row=campaign.plan['assignments']['PBS-S1']
    with pytest.raises(TimeoutError,match='fit'):
        driver.run_stage(campaign.root,campaign.root,row,16000,16000,
            lambda *args:pytest.fail('unexpected worker dispatch'),lambda:0,lambda:0)


def test_cpu_manager_rejects_failed_infra_before_science(campaign):
    env=dict(SLURM_JOB_ID='100',SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    with pytest.raises(RuntimeError,match='infrastructure failed'):
        manager.execute(campaign.root,control_loader=campaign.loader,
            submit=lambda root,kind,specs:campaign.calls.append(kind),
            observer=lambda *args:dict(status='failed'),
            qualify_gate=lambda *args:pytest.fail('unexpected qualification'),
            wall=lambda:c.epoch(c.LATEST)-3600,env=env,user='gfh527')
    assert campaign.calls==['W1-infra']


def test_ambiguous_attempt_observed_without_another_submission(campaign):
    calls=[]
    def submit(root,kind,specs):
        calls.append(kind)
        save(root/c.location(kind)/'attempt.json',dict(nonce=specs[kind].submission_nonce))
        raise OSError('acknowledgement lost')
    assert manager.release(campaign.root,'W1-P0',campaign.specs,submit) is None
    assert calls==['W1-P0']


def test_cpu_manager_accepts_controller_created_empty_driver_parent(campaign):
    (campaign.root/c.location('W1-manager')/'driver').mkdir(mode=0o700)
    env=dict(SLURM_JOB_ID='100',SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    observed=[]
    def observer(root,kind,specs):
        observed.append(kind)
        if kind=='W1-P0':
            save(root/c.location(kind)/'driver/complete.json',dict(status='validated',source_sha256=campaign.source))
        return dict(status='success')
    row=manager.execute(campaign.root,control_loader=campaign.loader,
        submit=lambda root,kind,specs:campaign.calls.append(kind),observer=observer,
        qualify_gate=lambda *args:None,terminal_gate=lambda *args:None,
        wall=lambda:c.epoch(c.LATEST)-3600,env=env,user='gfh527')
    assert row['status']=='validated' and campaign.calls==observed==['W1-infra','W1-P0']


def test_cpu_manager_rejects_retained_execution_evidence(campaign):
    save(campaign.root/c.location('W1-manager')/'driver/started.json',dict(at=1))
    env=dict(SLURM_JOB_ID='100',SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    with pytest.raises(FileExistsError,match='execution evidence'):
        manager.execute(campaign.root,control_loader=campaign.loader,
            submit=lambda *args:pytest.fail('unexpected release'),env=env,user='gfh527')

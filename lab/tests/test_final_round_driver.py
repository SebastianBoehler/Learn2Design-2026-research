"""Independent advancement, time admission and own-lane failure isolation."""
from pathlib import Path
from types import SimpleNamespace

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.final_round_campaign import driver


@pytest.fixture
def campaign(tmp_path):
    source = 'a'*64
    methods = dict(N=['N']*4,SG=['SG']*4,B=['B']*4,R2=['N','SG','SG','N'])
    rows, lanes, specs, files = {}, {}, {}, {}
    for lane, science in methods.items():
        stages = [('q'+str(i),method,True) for i,method in enumerate(dict.fromkeys(science))]
        stages += [('J'+str(i),method,False) for i,method in enumerate(science)]
        sequence=[]
        for case,method,qualification in stages:
            arm = f'{lane}-{case}-{method}'
            row = dict(arm=arm,method=method,case=case,qualification=qualification,
                package_sha256=method.lower()*64,stop_seconds=180 if lane=='R2' else 600,
                participant_runtime_cap_seconds=690 if lane=='R2' else 1440,
                validation_runtime_cap_seconds=60)
            if not qualification:
                row.update(stop_seconds=14400,participant_runtime_cap_seconds=16200,
                           validation_runtime_cap_seconds=600)
            rows[arm]=row
            save(tmp_path/f'assignments/{arm}.json',row)
            files[f'packages/{method}.zip']=row['package_sha256']
            sequence.append(arm)
        lanes[lane]=dict(sequence=sequence)
        identity=dict(job_id=str(100+len(specs)),source_sha256=source)
        specs[lane]=SimpleNamespace(identity=lambda job,template=identity:dict(template,job_id=job))
        save(tmp_path/f'lanes/{lane}/identity.json',identity)
    target=dict(cluster='galvani',account='gehler',partition='a100-galvani',user='gfh527')
    plan=dict(target=target,lanes=lanes,assignments=rows,schedule=dict(
        allocation_latest_start='2030-01-01T00:00:00+00:00',
        cluster_validation_finish_by='2030-01-02T00:00:00+00:00'))
    manifest=dict(source_sha256=source,files=files)
    save(tmp_path/'infra-smoke/qualification.json',dict(status='validated',source_sha256=source))
    calls=[]
    def runner(commands,deadline,absolute,cleanup=None):
        argv,out,err=commands[0]
        arm=Path(argv[argv.index('--assignment')+1]).stem
        calls.append((arm,'validation.py' in ' '.join(argv)))
        err.write_text('')
        if calls[-1][1]:
            row=rows[arm]
            save(out,dict(status='validated',source_sha256=source,
                job_id=str(100+list(lanes).index(arm.split('-')[0])),
                arm=arm,method=row['method'],zip_sha256=row['package_sha256'],
                qualification=row['qualification'],runtime_compatibility_sha256='c'*64))
        else:
            (tmp_path/f'results/{arm}').mkdir(parents=True,exist_ok=False)
            out.write_text('')
    return tmp_path,plan,manifest,specs,runner,calls


def execute(campaign,lane,runner=None,wall=lambda:100):
    root,plan,manifest,specs,normal,calls=campaign
    env=dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID=str(100+list(plan['lanes']).index(lane)),
        SLURM_JOB_GPUS='2')
    driver.execute(root,lane,runner=normal if runner is None else runner,wall=wall,mono=lambda:0,
                   env=env,user='gfh527',control_loader=lambda path:(manifest,plan,specs))


@pytest.mark.parametrize('lane',driver.LANES)
def test_each_lane_advances_without_any_sibling_receipt(campaign,lane):
    execute(campaign,lane)
    root,plan,_,_,_,calls=campaign
    assert [arm for arm,validation in calls if not validation] == plan['lanes'][lane]['sequence']
    assert len(calls)==2*len(plan['lanes'][lane]['sequence'])
    assert (root/f'lanes/{lane}/driver/complete.json').exists()
    assert all(not (root/f'lanes/{other}/driver/started.json').exists()
               for other in driver.LANES if other!=lane)


@pytest.mark.parametrize('validation_failure',[False,True])
def test_failure_stops_only_own_successors(campaign,validation_failure):
    normal=campaign[4]
    def fail(commands,*args):
        is_validation='validation.py' in ' '.join(commands[0][0])
        if is_validation==validation_failure:
            raise RuntimeError('own stage failed')
        return normal(commands,*args)
    with pytest.raises(RuntimeError,match='own stage'):
        execute(campaign,'SG',runner=fail)
    failed=list(campaign[5])
    assert len(failed)<=1
    execute(campaign,'N')
    execute(campaign,'B')
    root=campaign[0]
    assert (root/'lanes/SG/driver/failed.json').exists()
    assert not (root/'lanes/SG/driver/complete.json').exists()
    assert (root/'lanes/N/driver/complete.json').exists()
    assert (root/'lanes/B/driver/complete.json').exists()


def test_late_allocation_records_not_run_without_worker(campaign):
    with pytest.raises(TimeoutError,match='admission cutoff'):
        execute(campaign,'N',wall=lambda:driver.epoch('2030-01-01T00:00:01+00:00'))
    assert not campaign[5]
    assert (campaign[0]/'lanes/N/driver/not-run.json').exists()


def test_duplicate_invocation_never_reuses_driver(campaign):
    execute(campaign,'N')
    before=list(campaign[5])
    with pytest.raises(FileExistsError):
        execute(campaign,'N')
    assert campaign[5]==before


def test_infrastructure_failure_precedes_own_first_worker(campaign):
    save(campaign[0]/'infra-smoke/qualification.json',dict(status='failed',source_sha256='a'*64))
    with pytest.raises(ValueError,match='infrastructure'):
        execute(campaign,'N')
    assert not campaign[5]


def test_entire_stage_cap_reserved_before_dispatch(campaign):
    row=campaign[1]['assignments'][campaign[1]['lanes']['N']['sequence'][1]]
    with pytest.raises(TimeoutError,match='complete registered stage'):
        driver.run_stage(campaign[0],campaign[0],row,16800,16799,campaign[4],lambda:0,lambda:0)
    assert not campaign[5]


def test_early_worker_return_preserves_separate_validation_cap(campaign):
    root,plan,_,_,normal,_=campaign
    row=plan['assignments'][plan['lanes']['N']['sequence'][0]]
    clock=[100.]
    deadlines=[]
    def runner(commands,deadline,absolute,cleanup=None):
        deadlines.append((deadline,absolute))
        normal(commands,deadline,absolute,cleanup)
        if len(deadlines)==1:
            clock[0]+=300.
    driver.run_stage(root,root,row,99999.,99999.,runner,
                     lambda:10000.+clock[0],lambda:clock[0])
    assert deadlines[1] == (400.+row['validation_runtime_cap_seconds'],
                            10400.+row['validation_runtime_cap_seconds'])

"""Repeat admission and single-arm failure boundaries before deadline launch."""
import json
from pathlib import Path
import subprocess

import pytest

from lab.round3_repeat import driver
from lab.round3_repeat.preparation import TARGET

ROOT = Path(__file__).resolve().parents[2]
PREPARED = ROOT/'run_data/round3-repeat-20260930/prepared'


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value))


@pytest.fixture
def case(tmp_path, monkeypatch):
    arm = driver.ARMS[0]
    plan = json.loads((PREPARED/'repeat-plan.json').read_text())
    manifest = {'source_sha256':'source'}
    save(tmp_path/'repeat-plan.json',plan)
    save(tmp_path/'repeat-authorization.json', dict(campaign=driver.CAMPAIGN,
        source_sha256='source',authorized=True,arms=list(driver.ARMS),
        max_concurrent_gpus=4,max_allocated_gpu_seconds=67440))
    lane = tmp_path/'lanes'/arm
    spec = dict(task_id='repeat',submission_nonce='nonce',script_sha256='script')
    identity = dict(spec,job_id='42',experiment=driver.CAMPAIGN,source_sha256='source',
        nodes=1,tasks=1,gpus=1,cpus=4,memory='32G',time_limit='04:40:00',
        result_path=str(lane/'driver/complete.json'),
        **{k:TARGET[k] for k in ('cluster','user','account','partition','qos')})
    save(lane/'control/spec.json',spec)
    save(lane/'identity.json',identity)
    assigned = plan['assignments'][arm]
    save(tmp_path/f'assignments/{arm}.json',assigned)
    monkeypatch.setattr(driver,'verify_source',lambda _:manifest)
    env = dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID='42',SLURM_JOB_GPUS='3')
    return tmp_path,arm,assigned,env


def invoke(case, runner, at='2026-09-30T08:50:00+02:00'):
    root,arm,_,env=case
    driver.execute(root,arm,runner=runner,wall=lambda:driver.epoch(at),
                   mono=lambda:0.,env=env,user='gfh527')


def test_one_full_arm_then_validation(case):
    root,arm,assigned,_=case
    calls=[]
    def runner(commands,deadline,absolute,cleanup=None):
        argv,out,err=commands[0];calls.append(argv)
        if argv[0]=='srun':
            assert '--time=04:30:00' in argv
            assert deadline==16200 and cleanup[0]==16800
            out.write_text('complete');err.write_text('')
        else:
            save(out,dict(status='validated',arm=arm,method=assigned['method'],
                job_id='42',source_sha256='source',zip_sha256=assigned['package_sha256']))
    invoke(case,runner)
    assert len(calls)==2 and (root/f'lanes/{arm}/driver/complete.json').exists()
    with pytest.raises(FileExistsError):
        invoke(case,runner)


def test_late_start_never_launches(case):
    calls=[]
    with pytest.raises(TimeoutError):
        invoke(case,lambda *a:calls.append(a),'2026-09-30T09:00:00+02:00')
    assert not calls
    assert (case[0]/f'lanes/{case[1]}/driver/not-run.json').exists()


def test_worker_failure_retained_without_validation_or_retry(case):
    calls=[]
    def runner(*args):
        calls.append(args);raise RuntimeError('worker failure')
    with pytest.raises(RuntimeError,match='worker failure'):
        invoke(case,runner)
    assert len(calls)==1 and (case[0]/f'lanes/{case[1]}/driver/failed.json').exists()


def test_wrong_controller_or_assignment_never_runs(case):
    root,arm,assigned,_=case
    save(root/f'assignments/{arm}.json',dict(assigned,optimizer_seed=99))
    with pytest.raises(ValueError,match='assignment'):
        invoke(case,lambda *a:pytest.fail('must not launch'))


def test_frozen_repeat_uses_exact_packages_and_full_horizons():
    manifest=driver.verify_source(PREPARED)
    plan=driver.read(PREPARED/'repeat-plan.json')
    assert 4*16800+240==plan['max_allocated_gpu_seconds']
    assert set(plan['assignments'])==set(driver.ARMS)
    assert manifest['files']['packages/N.zip']=='3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96'
    for arm,row in plan['assignments'].items():
        assert row['budget_seconds']==row['stop_seconds']==14400
        script=PREPARED/f'lanes/{arm}/control/job.sbatch'
        subprocess.run(['bash','-n',str(script)],check=True)
        assert '#SBATCH --no-requeue' in script.read_text()
    assert plan['assignments']['F1repeat-N']['optimizer_seed']==930101
    assert plan['assignments']['F3repeat-N']['optimizer_seed']==930103

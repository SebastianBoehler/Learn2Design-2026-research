"""Allocated CPU bootstrap and controller supervision, without SSH or login daemons."""
import argparse
from dataclasses import replace
from datetime import datetime
import os
from pathlib import Path
import pwd
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.campaigns.remote_worker import submit_task
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.final_round_campaign.deployment import LANES, controls, location, read, save
from lab.final_round_campaign.dispatch import execute as dispatch


def epoch(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError('manager cutoff requires timezone')
    return stamp.timestamp()


def submit_controller(task_root,task):
    # A zero-GPU allocation must not export its empty CUDA mask to sbatch.
    clean = replace(task,command=('/usr/bin/env','-u','CUDA_VISIBLE_DEVICES',*task.command))
    return submit_task(task_root,clean)


def wait_outcomes(root,kinds,deadline,*,wall,sleep):
    while True:
        paths = {k:root/location(k)/'outcome.json' for k in kinds}
        if all(p.exists() for p in paths.values()):
            rows = {k:read(p) for k,p in paths.items()}
            if all(row.get('status') in ('success','failed') for row in rows.values()):
                return rows
        if wall() >= deadline:
            raise TimeoutError('allocated manager observation/admission cutoff passed')
        sleep(min(15.,max(0.,deadline-wall())))



def dispatched_lanes(root,specs,source):
    result, invalid = [], {}
    for lane in LANES:
        path = root/'dispatch/lanes'/(lane+'-dispatched.json')
        if not path.exists():
            continue
        row = read(path)
        if (row.get('source_sha256') != source or row.get('task_id') != specs[lane].task_id
                or row.get('status') not in ('starting','running')):
            invalid[lane] = dict(error='dispatched lane binding differs',row=row)
            continue
        result.append(lane)
    return tuple(result), invalid

def execute(root,*,control_loader=controls,dispatcher=dispatch,submit=submit_controller,
            wall=time.time,sleep=time.sleep,env=None,user=None):
    os.umask(0o077)
    root = Path(root).resolve(strict=True)
    manifest,plan,specs = control_loader(root)
    source = manifest['source_sha256']
    env = os.environ if env is None else env
    user = pwd.getpwuid(os.getuid()).pw_name if user is None else user
    job = env.get('SLURM_JOB_ID','')
    expected = dict(SLURM_CLUSTER_NAME=plan['target']['cluster'],
        SLURM_JOB_ACCOUNT=plan['target']['account'],SLURM_JOB_PARTITION=plan['target']['partition'],
        SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='1',SLURM_MEM_PER_NODE='4096')
    if (not job.isdigit() or user != plan['target']['user']
            or any(env.get(k) != v for k,v in expected.items())
            or env.get('SLURM_JOB_GPUS') not in (None,'')
            or read(root/'manager/identity.json') != specs['manager'].identity(job)):
        raise ValueError('exact zero-GPU manager allocation differs')
    state = root/'manager/driver'
    state.mkdir(mode=0o700,parents=True,exist_ok=True)
    if any(state.iterdir()):
        raise FileExistsError('allocated manager already contains evidence')
    save(state/'started.json',dict(status='bootstrap',source_sha256=source,job_id=job,
                                 started_at=wall(),objective_evaluations=0))
    try:
        admission = epoch(plan['schedule']['allocation_latest_start'])
        if wall() >= admission:
            raise TimeoutError('full-lane admission window closed before manager bootstrap')
        dispatcher(root,'infra',submit=submit,wall=wall)
        infra = wait_outcomes(root,('infra',),admission,wall=wall,sleep=sleep)['infra']
        if infra.get('status') != 'success':
            raise RuntimeError('allocated infrastructure controller failed')
        # dispatch validates raw runtime, exact terminal identity and source first.
        dispatch_error = None
        try:
            dispatcher(root,'lanes',submit=submit,wall=wall)
        except Exception as error:
            dispatch_error = f'{type(error).__name__}: {error}'
            save(state/'partial-dispatch-failure.json',dict(status='partial_dispatch_failure',
                source_sha256=source,error=dispatch_error,automatic_replacements=False))
        launched, invalid_dispatch = dispatched_lanes(root,specs,source)
        if invalid_dispatch:
            save(state/'invalid-dispatch-bindings.json',dict(source_sha256=source,
                 invalid_lanes=invalid_dispatch,automatic_replacements=False))
        missing = [lane for lane in LANES if lane not in launched]
        save(state/'lanes-dispatched.json',dict(status='controllers_dispatched',
            source_sha256=source,job_id=job,lanes=list(launched),missing_lanes=missing,at=wall()))
        if not launched:
            raise RuntimeError('no source-bound lane controller was dispatched')
        final = epoch(plan['schedule']['cluster_validation_finish_by'])+600
        outcomes = wait_outcomes(root,launched,final,wall=wall,sleep=sleep)
        for lane,row in outcomes.items():
            spec = specs[lane]
            fields = dict(task_id=spec.task_id,submission_nonce=spec.submission_nonce,
                source_sha256=source,script_sha256=spec.script_sha256,
                cluster=spec.cluster,user=spec.user,experiment=spec.experiment)
            if any(row.get(k) != v for k,v in fields.items()):
                raise ValueError('own controller outcome binding differs: '+lane)
            if row.get('status') == 'success':
                validate_outcome(row,spec)
        failures = {k:r for k,r in outcomes.items() if r.get('status') != 'success'}
        row = dict(status='all_controllers_terminal',source_sha256=source,job_id=job,
            outcomes=outcomes,failed_lanes=sorted(set(failures)|set(missing)),
            missing_dispatch_lanes=missing,invalid_dispatch_bindings=invalid_dispatch,
            dispatch_error=dispatch_error,objective_evaluations=0,
            ended_at=wall())
        save(state/'complete.json',row)
        return row
    except BaseException as error:
        save(state/'failed.json',dict(status='failed',source_sha256=source,job_id=job,
            error=f'{type(error).__name__}: {error}',automatic_replacements=False))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    execute(parser.parse_args().root)

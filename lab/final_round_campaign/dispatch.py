"""One-shot controller dispatch after a verified infrastructure gate."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.remote_tasks import RemoteTaskSpec
from lab.campaigns.remote_worker import submit_task
from lab.round3_campaign.runtime import check
from lab.final_round_campaign.deployment import (
    CAMPAIGN, LANES, PYTHON, REMOTE, controls, digest, location, read, save)
from lab.final_round_campaign.validation import check_environment


def qualify_infrastructure(root,spec):
    directory = root/'infra-smoke'
    outcome = read(directory/'outcome.json')
    validate_outcome(outcome,spec)
    job = outcome['job_id']
    if (read(directory/'identity.json') != spec.identity(job)
            or digest(directory/'result.json') != outcome['result_sha256']
            or read(directory/'terminal.json') != dict(spec.identity(job),
                schema='learn2design.slurm-terminal.v1',state='COMPLETED',exit_code='0:0',
                elapsed=outcome['elapsed'],result_sha256=outcome['result_sha256'])):
        raise ValueError('infrastructure terminal identity differs')
    result,runtime,metadata,policy = (read(p) for p in (directory/'result.json',
        directory/'runtime.json',directory/'runtime-metadata.json',root/'runtime-policy.json'))
    check(runtime,policy)
    check_environment(root,runtime)
    if (result.get('source_sha256') != spec.source_sha256 or result.get('status') != 'success'
            or result.get('experiment') != CAMPAIGN or result.get('task_id') != spec.task_id
            or result.get('job_id') != job or runtime['job_id'] != job
            or runtime['gpu_uuid'] != result['gpu']['uuid']
            or len(result['cuda_visible_devices']) != 1
            or metadata.get('source_sha256') != spec.source_sha256
            or metadata.get('packages') != policy['packages']
            or metadata.get('runtime_policy_sha256') != digest(root/'runtime-policy.json')
            or metadata.get('executable') != PYTHON or metadata.get('objective_evaluations') != 0):
        raise ValueError('allocated infrastructure proof differs')
    return dict(status='validated',source_sha256=spec.source_sha256,job_id=job,
        runtime_compatibility_sha256=runtime['runtime_compatibility_sha256'],
        files={n:digest(directory/n) for n in ('runtime.json','runtime-metadata.json',
            'result.json','identity.json','terminal.json','outcome.json')})


def cutoff(plan):
    value = datetime.fromisoformat(plan['schedule']['allocation_latest_start'])
    if value.tzinfo is None:
        raise ValueError('admission cutoff requires timezone')
    return value.timestamp()


def execute(root,phase,*,submit=submit_task,wall=time.time):
    os.umask(0o077)
    root = Path(root).resolve(strict=True)
    manifest,plan,specs = controls(root)
    if phase not in ('infra','lanes'):
        raise ValueError('unknown dispatch phase')
    state = root/'dispatch'/phase
    state.mkdir(parents=True,mode=0o700,exist_ok=False)
    source = manifest['source_sha256']
    save(state/'started.json',dict(status='checking',source_sha256=source))
    try:
        if phase == 'lanes':
            qualification = qualify_infrastructure(root,specs['infra'])
            save(root/'infra-smoke/qualification.json',qualification)
        kinds = ('infra',) if phase == 'infra' else LANES
        failures = {}
        for kind in kinds:
            try:
                if wall() >= cutoff(plan):
                    raise TimeoutError('full-lane admission window closed')
                task = build_remote_task(specs[kind],remote_python='/usr/bin/python3',
                                         remote_repo=REMOTE/'repo')
                save(state/(kind+'-intent.json'),task.as_dict())
                result = submit(root/'observer',task)
                if result.task_id != task.task_id or result.status not in ('starting','running'):
                    raise RuntimeError('controller did not start: '+result.status)
                save(state/(kind+'-dispatched.json'),dict(task_id=task.task_id,
                    status=result.status,pid=result.pid,source_sha256=source))
            except Exception as error:
                failures[kind] = f'{type(error).__name__}: {error}'
                save(state/(kind+'-failed.json'),dict(status='failed',error=failures[kind],
                    source_sha256=source))
        if failures:
            raise RuntimeError('one-shot dispatch failure: '+repr(failures))
        row = dict(status='controllers_dispatched',tasks=list(kinds),source_sha256=source)
        save(state/'complete.json',row)
        return row
    except BaseException as error:
        save(state/'failed.json',dict(status='failed',error=f'{type(error).__name__}: {error}',
                                    source_sha256=source))
        raise


def remote_task(phase):
    if phase not in ('infra','lanes'):
        raise ValueError('unknown dispatch phase')
    return RemoteTaskSpec(task_id=REMOTE.name+'-dispatch-'+phase,
        command=('/usr/bin/python3','-m','lab.final_round_campaign.dispatch',
                 '--root',str(REMOTE),'--phase',phase),cwd=str(REMOTE),
        env={'PYTHONPATH':str(REMOTE/'repo')},
        result_path=str(REMOTE/'dispatch'/phase/'complete.json'),deadline_seconds=300)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',required=True,type=Path)
    parser.add_argument('--phase',required=True,choices=('infra','lanes'))
    args = parser.parse_args()
    execute(args.root,args.phase)

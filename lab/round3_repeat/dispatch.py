"""Durable on-cluster runtime gate and four exact one-shot controller dispatches."""
import argparse
from pathlib import Path
import sys
import time

from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.remote_worker import submit_task
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.round3_campaign.driver import digest, epoch, read, save, verify_source
from lab.round3_campaign.runtime import check, with_memory_request
from .driver import ARMS, CAMPAIGN

PREDECESSOR = Path('/mnt/lustre/work/gehler/gfh527/learn2design/round3-repeat-20260930-0845')
PREDECESSOR_SOURCE = 'f1df25568416cf5c8bd0995155d54b3826b8bdff315fa24aa3a7a4fdcca12968'
INFRA_JOB = '2928369'


def qualify(root, predecessor=PREDECESSOR):
    """Reuse one allocated probe only across identical executed runtime boundaries."""
    original, current = verify_source(predecessor), verify_source(root)
    if original['source_sha256'] != PREDECESSOR_SOURCE:
        raise ValueError('predecessor source differs')
    shared = ('runtime-policy.json', 'repo/lab/round3_campaign/worker.py',
        'repo/lab/round3_campaign/validation.py', 'repo/lab/round3_campaign/runtime.py',
        'repo/lab/round3_campaign/deployment.py', 'repo/lab/experiment_context.py',
        'repo/lab/experiment_scoring.py', 'packages/N.zip', 'packages/R.zip')
    if any(original['files'][key] != current['files'][key] for key in shared):
        raise ValueError('executed qualification boundary changed')
    directory = predecessor / 'infra-smoke'
    spec = SlurmJobSpec.from_dict(read(directory / 'control/spec.json'))
    outcome = read(directory / 'outcome.json')
    validate_outcome(outcome, spec)
    identity, terminal = read(directory / 'identity.json'), read(directory / 'terminal.json')
    if (outcome['job_id'] != INFRA_JOB or identity != spec.identity(INFRA_JOB)
            or terminal != dict(spec.identity(INFRA_JOB), schema='learn2design.slurm-terminal.v1',
                state='COMPLETED', exit_code='0:0', elapsed=outcome['elapsed'],
                result_sha256=outcome['result_sha256'])
            or digest(directory / 'result.json') != outcome['result_sha256']):
        raise ValueError('qualification terminal binding differs')
    runtime = read(directory / 'runtime.json')
    policy = read(root / 'runtime-policy.json')
    check(runtime, dict(with_memory_request(policy, 8 * 1024**3), cpu_limit=2))
    metadata = read(directory / 'runtime-metadata.json')
    result = read(directory / 'result.json')
    if (runtime['job_id'] != INFRA_JOB or result['gpu']['uuid'] != runtime['gpu_uuid']
            or result['status'] != 'success' or result['job_id'] != INFRA_JOB
            or metadata['runtime_policy_sha256'] != digest(root / 'runtime-policy.json')
            or metadata['packages'] != policy['packages'] or metadata['objective_evaluations'] != 0):
        raise ValueError('qualification runtime/result differs')
    return dict(status='validated', predecessor_source=PREDECESSOR_SOURCE,
        source_sha256=current['source_sha256'], job_id=INFRA_JOB,
        boundary={key: current['files'][key] for key in shared},
        files={str(p.relative_to(directory)): digest(p) for p in directory.rglob('*') if p.is_file()})


def execute(root, *, predecessor=PREDECESSOR, submit=submit_task, wall=time.time, sleep=time.sleep):
    root = Path(root).resolve(strict=True)
    manifest, plan = verify_source(root), read(root / 'repeat-plan.json')
    authority = read(root / 'repeat-authorization.json')
    if (plan['campaign'] != CAMPAIGN or authority.get('authorized') is not True
            or authority.get('source_sha256') != manifest['source_sha256']
            or authority.get('arms') != list(ARMS) or authority.get('max_concurrent_gpus') != 4
            or authority.get('max_allocated_gpu_seconds') != 67440):
        raise ValueError('dispatch scope differs')
    deployment = read(root / 'repeat-deployment.json')
    tasks = []
    for arm in ARMS:
        lane = root / 'lanes' / arm
        spec = SlurmJobSpec.from_dict(read(lane / 'control/spec.json'))
        if (spec.as_dict() != deployment['tasks'][arm] or spec.campaign_dir != lane
                or spec.source_sha256 != manifest['source_sha256']
                or digest(lane / 'control/job.sbatch') != spec.script_sha256
                or spec.time_limit != '04:40:00' or spec.gpus != 1):
            raise ValueError('dispatch controls differ')
        tasks.append((arm, build_remote_task(spec, remote_python='/usr/bin/python3',
                                            remote_repo=root / 'repo')))
    state = root / 'dispatch'
    state.mkdir(mode=0o700, exist_ok=False)
    save(state / 'started.json', dict(status='waiting_for_runtime_gate',
        source_sha256=manifest['source_sha256'], predecessor_job_id=INFRA_JOB))
    try:
        while not (predecessor / 'infra-smoke/outcome.json').exists():
            if wall() >= epoch(plan['latest_start']):
                raise TimeoutError('infrastructure missed repeat admission cutoff')
            sleep(15)
        if wall() >= epoch(plan['latest_start']):
            raise TimeoutError('repeat dispatch cutoff passed')
        save(state / 'runtime-qualification.json', qualify(root, predecessor))
        for arm, task in tasks:
            save(state / f'{arm}-intent.json', task.as_dict())
            result = submit(root / 'observer', task)
            if result.status not in ('starting', 'running'):
                raise RuntimeError('scientific controller did not start: ' + result.status)
            save(state / f'{arm}-dispatched.json', dict(task_id=task.task_id,
                status=result.status, pid=result.pid, source_sha256=manifest['source_sha256']))
        save(state / 'complete.json', dict(status='four_controllers_dispatched',
                                         arms=list(ARMS), source_sha256=manifest['source_sha256']))
    except BaseException as error:
        save(state / 'failed.json', dict(status='failed', error=f'{type(error).__name__}: {error}',
                                        source_sha256=manifest['source_sha256']))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    execute(parser.parse_args().root)

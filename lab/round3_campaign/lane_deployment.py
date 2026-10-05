"""Source-bound controls for three independent one-GPU Round 3 lanes."""
import argparse
from dataclasses import replace
from datetime import datetime, timezone
import json
from pathlib import Path
import shlex
import tempfile

from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.mlcloud_resilient_tasks import run_resilient_task
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.slurm_spec import SlurmJobSpec
from .deployment import FLAGS, PROBE, WORK, approved, write_control
from .driver import CAMPAIGN, METHODS, digest, read, save


def render(prepared, *, nonce_prefix):
    prepared = Path(prepared).resolve()
    manifest, plan = approved(prepared)
    target, source = plan['target'], manifest['source_sha256']
    remote = Path(target['remote_root'])
    if not remote.is_absolute() or not remote.is_relative_to(WORK) or remote == WORK or '..' in remote.parts:
        raise ValueError('independent lanes require exact private WORK root')
    if (plan.get('execution_model') != 'independent_lanes'
            or plan['resources']['independent_lanes'] != dict(count=3, gpus_per_lane=1,
                cpus_per_lane=4, memory_gib_per_lane=32, seconds_per_lane=35100)):
        raise ValueError('independent lane plan differs')
    authority = read(prepared / 'authorization.json')
    if authority.get('execution_model') != 'independent_lanes' or authority.get('methods') != list(METHODS):
        raise ValueError('independent lane authorization differs')
    if (prepared / 'deployment.json').exists():
        raise FileExistsError('deployment already rendered')
    python, controller, repo = target['runtime_executable'], '/usr/bin/python3', remote / 'repo'
    with tempfile.TemporaryDirectory(prefix='round3-lane-infra-') as temporary:
        infra = prepare_smoke_plan(Path(temporary), task_id=nonce_prefix + '-infra',
            submission_nonce=nonce_prefix + '-infra', cluster='galvani', user='gfh527',
            account='gehler', partition='a100-galvani', qos='normal',
            remote_campaign=remote / 'infra-smoke', remote_root=repo,
            remote_python=controller, source_sha256=source)
    infra = replace(infra, time_limit='00:04:00')
    batch = render_smoke_batch(infra, remote_python=controller, remote_root=repo).decode()
    probe = shlex.join(['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
        '--gpus-per-task=1', '--gpu-bind=single:1', '--cpus-per-task=2', '--cpu-bind=threads',
        '--mem=8G', '--time=00:03:00', '--kill-on-bad-exit=1', '--wait=10', python,
        '-I', '-B', '-c', PROBE, str(remote / 'runtime-policy.json'),
        str(remote / 'infra-smoke/runtime-metadata.json')])
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    batch = batch.replace('\nexec ', '\n' + FLAGS + probe + '\nexec ', 1)
    tasks = {'infra': write_control(prepared / 'infra-smoke/control', infra, batch.encode()).as_dict()}
    for method in METHODS:
        lane = remote / 'lanes' / method
        nonce = nonce_prefix + '-lane-' + method.lower()
        spec = SlurmJobSpec(task_id=nonce, experiment=CAMPAIGN, submission_nonce=nonce,
            job_name=nonce, cluster='galvani', user='gfh527', account='gehler',
            partition='a100-galvani', qos='normal', campaign_dir=lane,
            stdout_path=lane / 'logs/%j.out', stderr_path=lane / 'logs/%j.err',
            result_path=lane / 'driver/complete.json', source_sha256=source,
            script_sha256='0' * 64, nodes=1, tasks=1, gpus=1, cpus=4, memory='32G',
            time_limit='09:45:00', controller_timeout_seconds=86400)
        batch = render_smoke_batch(spec, remote_python=python, remote_root=repo).decode()
        batch = batch[:batch.rfind('\nexec ')] + '\n' + FLAGS + 'exec ' + shlex.join([
            python, '-I', '-B', str(repo / 'lab/round3_campaign/lane_driver.py'),
            '--root', str(remote), '--method', method]) + '\n'
        batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
        tasks[method] = write_control(prepared / 'lanes' / method / 'control', spec, batch.encode()).as_dict()
    row = dict(campaign=CAMPAIGN, execution_model='independent_lanes', source_sha256=source,
               remote_root=str(remote), runtime_python=python, controller_python=controller,
               ssh_alias='mlcloud-galvani', tasks=tasks)
    save(prepared / 'deployment.json', row)
    return row


def control(prepared, kind):
    if kind not in ('infra', *METHODS):
        raise ValueError('unknown independent lane')
    deployment = read(prepared / 'deployment.json')
    directory = prepared / ('infra-smoke/control' if kind == 'infra' else f'lanes/{kind}/control')
    spec = SlurmJobSpec.from_dict(read(directory / 'spec.json'))
    if spec.as_dict() != deployment['tasks'][kind] or digest(directory / 'job.sbatch') != spec.script_sha256:
        raise ValueError('independent lane control changed')
    return spec, deployment


def observe(prepared, kind, *, action='run', observer_task_id=None,
            client_factory=MlcloudRemoteTaskClient, runner=run_resilient_task):
    prepared = Path(prepared).resolve()
    manifest, plan = approved(prepared)
    spec, deployment = control(prepared, kind)
    if spec.source_sha256 != manifest['source_sha256']:
        raise ValueError('independent lane source differs')
    uploaded = read(prepared / 'uploaded.json')
    if (uploaded.get('source_sha256') != manifest['source_sha256']
            or uploaded.get('remote_root') != deployment['remote_root']
            or uploaded.get('control_hashes') != {k: v['script_sha256'] for k, v in deployment['tasks'].items()}):
        raise ValueError('staged independent controls differ')
    if kind != 'infra':
        gate = read(prepared / 'infrastructure-validation.json')
        if (gate['status'] != 'validated' or gate['source_sha256'] != manifest['source_sha256']
                or any(digest(prepared / 'retained/infra-smoke' / name) != sha
                       for name, sha in gate['files'].items())):
            raise ValueError('independent lane requires retained qualified infrastructure')
    remote = Path(deployment['remote_root'])
    task = build_remote_task(spec, remote_python=deployment['controller_python'],
                            remote_repo=remote / 'repo', action=action, observer_task_id=observer_task_id)
    execution = prepared / 'execution'
    execution.mkdir(mode=0o700, exist_ok=True)
    intent = execution / f'{task.task_id}.json'
    if intent.exists():
        if read(intent) != task.as_dict():
            raise ValueError('existing lane observer task differs')
    else:
        if (kind != 'infra' and action == 'run' and datetime.now(timezone.utc)
                >= datetime.fromisoformat(plan['schedule']['bundle_latest_start'])):
            raise ValueError('new lane dispatch cutoff passed')
        save(intent, task.as_dict())
    client = client_factory(ssh_alias='mlcloud-galvani', expected_cluster='galvani',
        expected_user='gfh527', remote_python=deployment['controller_python'],
        remote_root=str(remote / 'repo'), task_root=str(remote / 'observer'),
        local_result=execution / f'{task.task_id}-outcome.json')
    return runner(client, task, validate=lambda row: validate_outcome(row, spec),
                  poll_seconds=15, recovery_seconds=300)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('render', 'observe'))
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--nonce-prefix')
    parser.add_argument('--kind', choices=('infra', *METHODS))
    parser.add_argument('--controller-action', choices=('run', 'recover'), default='run')
    parser.add_argument('--observer-task-id')
    args = parser.parse_args()
    if args.action == 'render':
        if not args.nonce_prefix:
            parser.error('render requires a unique nonce prefix')
        result = render(args.prepared, nonce_prefix=args.nonce_prefix)
    else:
        if args.kind is None:
            parser.error('observe requires an exact lane')
        result = observe(args.prepared, args.kind, action=args.controller_action,
                         observer_task_id=args.observer_task_id)
    print(json.dumps(result, indent=2))

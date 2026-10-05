"""Source-bound infrastructure and one additional N/R pair allocation."""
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
from .deployment import FLAGS, PROBE, WORK, write_control
from .driver import CAMPAIGN, digest, read, save
from .pair_driver import approved
from .runtime import check, with_memory_request


def render(prepared, nonce_prefix):
    prepared = Path(prepared).resolve()
    manifest, plan, _ = approved(prepared)
    remote = Path(plan['target']['remote_root'])
    if not remote.is_absolute() or not remote.is_relative_to(WORK) or remote == WORK or '..' in remote.parts:
        raise ValueError('supplement needs a new exact private WORK root')
    if (prepared / 'deployment.json').exists():
        raise FileExistsError('supplement controls already rendered')
    repo, python, controller = remote / 'repo', plan['target']['runtime_executable'], '/usr/bin/python3'
    source = manifest['source_sha256']
    with tempfile.TemporaryDirectory(prefix='round3-pair-infra-') as temporary:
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
    batch = batch.replace('#SBATCH --nodes=1', '#SBATCH --nodes=1\n#SBATCH --exclude=galvani-cn213', 1)
    batch = batch.replace('\nexec ', '\n' + FLAGS + probe + '\nexec ', 1)
    tasks = {'infra': write_control(prepared / 'infra-smoke/control', infra, batch.encode()).as_dict()}
    lane, nonce = remote / 'pair', nonce_prefix + '-pair'
    spec = SlurmJobSpec(task_id=nonce, experiment=CAMPAIGN, submission_nonce=nonce,
        job_name=nonce, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', campaign_dir=lane,
        stdout_path=lane / 'logs/%j.out', stderr_path=lane / 'logs/%j.err',
        result_path=lane / 'driver/complete.json', source_sha256=source,
        script_sha256='0' * 64, nodes=1, tasks=1, gpus=1, cpus=4, memory='32G',
        time_limit='09:15:00', controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=python, remote_root=repo).decode()
    batch = batch[:batch.rfind('\nexec ')] + '\n' + FLAGS + 'exec ' + shlex.join([
        python, '-I', '-B', str(repo / 'lab/round3_campaign/pair_driver.py'),
        '--root', str(remote)]) + '\n'
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    batch = batch.replace('#SBATCH --nodes=1', '#SBATCH --nodes=1\n#SBATCH --exclude=galvani-cn213', 1)
    tasks['pair'] = write_control(prepared / 'pair/control', spec, batch.encode()).as_dict()
    row = dict(campaign=CAMPAIGN, source_sha256=source, remote_root=str(remote),
               runtime_python=python, controller_python=controller,
               ssh_alias='mlcloud-galvani', tasks=tasks)
    save(prepared / 'deployment.json', row)
    return row


def control(prepared, kind):
    if kind not in ('infra', 'pair'):
        raise ValueError('unknown supplemental allocation')
    deployment = read(prepared / 'deployment.json')
    folder = prepared / ('infra-smoke/control' if kind == 'infra' else 'pair/control')
    spec = SlurmJobSpec.from_dict(read(folder / 'spec.json'))
    if spec.as_dict() != deployment['tasks'][kind] or digest(folder / 'job.sbatch') != spec.script_sha256:
        raise ValueError('supplemental control changed')
    return spec, deployment


def validate_infrastructure(prepared):
    prepared = Path(prepared).resolve()
    manifest, _, _ = approved(prepared)
    spec, deployment = control(prepared, 'infra')
    retained = prepared / 'retained/infra-smoke'
    outcome, identity, terminal, result = [read(retained / f'{n}.json')
                                         for n in ('outcome', 'identity', 'terminal', 'result')]
    validate_outcome(outcome, spec)
    job = outcome['job_id']
    expected_terminal = dict(spec.identity(job), schema='learn2design.slurm-terminal.v1',
        state='COMPLETED', exit_code='0:0', elapsed=outcome['elapsed'], result_sha256=outcome['result_sha256'])
    if identity != spec.identity(job) or terminal != expected_terminal:
        raise ValueError('supplement infrastructure terminal identity differs')
    if (digest(retained / 'result.json') != outcome['result_sha256']
            or result.get('status') != 'success' or result.get('job_id') != job
            or result.get('task_id') != spec.task_id or result.get('experiment') != spec.experiment
            or result.get('schema') != 'learn2design.mlcloud-smoke.v1'
            or result['slurm']['nodes'] != '1' or result['slurm']['tasks'] != '1'
            or len(result['cuda_visible_devices']) != 1):
        raise ValueError('supplement infrastructure result differs')
    policy, runtime, metadata = [read(path) for path in
        (prepared / 'runtime-policy.json', retained / 'runtime.json', retained / 'runtime-metadata.json')]
    check(runtime, dict(with_memory_request(policy, 8 * 1024**3), cpu_limit=2))
    if (runtime['job_id'] != job or runtime['gpu_uuid'] != result['gpu']['uuid']
            or result['gpu']['name'] != policy['gpu_name']
            or metadata['runtime_policy_sha256'] != digest(prepared / 'runtime-policy.json')
            or metadata['packages'] != policy['packages']
            or metadata['executable'] != deployment['runtime_python']
            or metadata['objective_evaluations'] != 0):
        raise ValueError('supplement infrastructure runtime differs')
    row = dict(status='validated', source_sha256=manifest['source_sha256'], job_id=job,
        files={str(p.relative_to(retained)): digest(p) for p in sorted(retained.rglob('*')) if p.is_file()})
    save(prepared / 'infrastructure-validation.json', row)
    return row


def observe(prepared, kind, *, action='run', observer_task_id=None,
            client_factory=MlcloudRemoteTaskClient, runner=run_resilient_task):
    prepared = Path(prepared).resolve()
    manifest, plan, _ = approved(prepared)
    spec, deployment = control(prepared, kind)
    uploaded = read(prepared / 'uploaded.json')
    if (spec.source_sha256 != manifest['source_sha256']
            or uploaded.get('source_sha256') != manifest['source_sha256']
            or uploaded.get('remote_root') != deployment['remote_root']
            or uploaded.get('control_hashes') != {k: v['script_sha256'] for k, v in deployment['tasks'].items()}):
        raise ValueError('supplement staged source/controls differ')
    if kind == 'pair':
        receipt = read(prepared / 'infrastructure-validation.json')
        if (receipt['status'] != 'validated' or receipt['source_sha256'] != manifest['source_sha256']
                or any(digest(prepared / 'retained/infra-smoke' / n) != h for n, h in receipt['files'].items())):
            raise ValueError('pair requires retained qualified infrastructure')
    remote = Path(deployment['remote_root'])
    task = build_remote_task(spec, remote_python=deployment['controller_python'],
                            remote_repo=remote / 'repo', action=action, observer_task_id=observer_task_id)
    execution = prepared / 'execution'
    execution.mkdir(mode=0o700, exist_ok=True)
    intent = execution / f'{task.task_id}.json'
    if intent.exists():
        if read(intent) != task.as_dict():
            raise ValueError('existing pair observer task differs')
    else:
        if kind == 'pair' and action == 'run' and datetime.now(timezone.utc) >= datetime.fromisoformat(plan['schedule']['bundle_latest_start']):
            raise ValueError('new supplemental dispatch cutoff passed')
        save(intent, task.as_dict())
    client = client_factory(ssh_alias='mlcloud-galvani', expected_cluster='galvani', expected_user='gfh527',
        remote_python=deployment['controller_python'], remote_root=str(remote / 'repo'),
        task_root=str(remote / 'observer'), local_result=execution / f'{task.task_id}-outcome.json')
    return runner(client, task, validate=lambda row: validate_outcome(row, spec),
                  poll_seconds=15, recovery_seconds=300)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('render', 'observe', 'validate-infra'))
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--nonce-prefix')
    parser.add_argument('--kind', choices=('infra', 'pair'))
    args = parser.parse_args()
    if args.action == 'render':
        row = render(args.prepared, args.nonce_prefix)
    elif args.action == 'validate-infra':
        row = validate_infrastructure(args.prepared)
    else:
        row = observe(args.prepared, args.kind)
    print(json.dumps(row, indent=2))

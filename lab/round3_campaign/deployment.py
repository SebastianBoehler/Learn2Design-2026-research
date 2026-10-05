"""Exact Galvani controls and reconnectable observation for the approved bundle."""
import argparse
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import tempfile

from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber as save_bytes
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.mlcloud_resilient_tasks import run_resilient_task
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.slurm_spec import SlurmJobSpec
from .driver import CAMPAIGN, digest, read, verify_source
from .runtime import check as check_runtime, with_memory_request

WORK = Path('/mnt/lustre/work/gehler/gfh527/learn2design')
FLAGS = ('export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
         'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
         'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n')
PROBE = '''import hashlib,importlib.metadata,importlib.util,json,pathlib,platform,sys
def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
policy_path,output=map(pathlib.Path,sys.argv[1:])
policy=json.loads(policy_path.read_text())
packages={name:importlib.metadata.version(name) for name in policy['packages']}
if packages != policy['packages']: raise ValueError('installed runtime packages differ')
save=load(policy_path.parent/'repo/lab/campaigns/durable_artifacts.py').write_json_durable_no_clobber
module=load(policy_path.parent/'repo/lab/round3_campaign/runtime.py')
infra_policy=dict(module.with_memory_request(policy,8*1024**3),cpu_limit=2)
runtime=module.capture(infra_policy)
save(output.with_name('runtime.json'),runtime)
module.check(runtime,infra_policy)
row=dict(packages=packages,python=platform.python_version(),executable=sys.executable,
         runtime_policy_sha256=hashlib.sha256(policy_path.read_bytes()).hexdigest(),
         objective_evaluations=0)
save(output,row)
'''


def approved(prepared):
    manifest, plan = verify_source(prepared), read(prepared / 'plan.json')
    if plan['campaign'] != CAMPAIGN or plan['target']['ssh_alias'] != 'mlcloud-galvani':
        raise ValueError('deployment requires the approved Galvani campaign')
    expected = dict(cluster='galvani', user='gfh527', account='gehler',
                    partition='a100-galvani', qos='normal')
    if any(plan['target'].get(k) != v for k, v in expected.items()):
        raise ValueError('frozen Galvani identity differs')
    authority = read(prepared / 'authorization.json')
    required = dict(campaign=CAMPAIGN, source_sha256=manifest['source_sha256'],
                    authorized=True, max_concurrent_gpus=3, max_allocated_gpu_seconds=105600)
    if any(authority.get(k) != v for k, v in required.items()):
        raise ValueError('exact source authorization is missing')
    return manifest, plan


def write_control(directory, spec, batch):
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest(),
                   controller_timeout_seconds=86400)
    spec.validate()
    directory.mkdir(parents=True, mode=0o700, exist_ok=False)
    save_bytes(directory / 'job.sbatch', batch)
    save(directory / 'spec.json', spec.as_dict())
    return spec


def render(prepared, *, remote_root, runtime_python, controller_python, nonce_prefix):
    prepared, remote_root = Path(prepared).resolve(), Path(remote_root)
    manifest, plan = approved(prepared)
    if (not remote_root.is_absolute() or not remote_root.is_relative_to(WORK)
            or remote_root == WORK or '..' in remote_root.parts
            or not Path(runtime_python).is_absolute() or not Path(controller_python).is_absolute()):
        raise ValueError('deployment requires exact absolute WORK/runtime paths')
    if (str(remote_root) != plan['target']['remote_root']
            or runtime_python != plan['target']['runtime_executable']):
        raise ValueError('deployment path differs from frozen preflight target')
    source, repo = manifest['source_sha256'], remote_root / 'repo'
    if (prepared / 'deployment.json').exists():
        raise FileExistsError('deployment already rendered')
    with tempfile.TemporaryDirectory(prefix='round3-infra-render-') as temporary:
        infra = prepare_smoke_plan(Path(temporary), task_id=nonce_prefix + '-infra',
            submission_nonce=nonce_prefix + '-infra', cluster='galvani', user='gfh527',
            account='gehler', partition='a100-galvani', qos='normal',
            remote_campaign=remote_root / 'infra-smoke', remote_root=repo,
            remote_python=controller_python, source_sha256=source)
    # 38 GPU-seconds spent; four infrastructure minutes leave 22 under the total cap.
    infra = replace(infra, time_limit='00:04:00')
    batch = render_smoke_batch(infra, remote_python=controller_python, remote_root=repo).decode()
    probe = shlex.join(['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
                       '--gpus-per-task=1', '--gpu-bind=single:1', '--cpus-per-task=2',
                       '--cpu-bind=threads', '--mem=8G', '--time=00:03:00',
                       '--kill-on-bad-exit=1', '--wait=10', runtime_python, '-I', '-B', '-c', PROBE,
                       str(remote_root / 'runtime-policy.json'),
                       str(remote_root / 'infra-smoke/runtime-metadata.json')])
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    batch = batch.replace('\nexec ', '\n' + FLAGS + probe + '\nexec ', 1)
    infra = write_control(prepared / 'infra-smoke/control', infra, batch.encode())
    bundle = SlurmJobSpec(task_id=nonce_prefix + '-bundle', experiment=CAMPAIGN,
        submission_nonce=nonce_prefix + '-bundle', job_name=nonce_prefix + '-bundle',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', campaign_dir=remote_root, stdout_path=remote_root / 'logs/%j.out',
        stderr_path=remote_root / 'logs/%j.err', result_path=remote_root / 'driver/complete.json',
        source_sha256=source, script_sha256='0' * 64, nodes=1, tasks=3, gpus=3, cpus=4,
        memory='96G', time_limit='09:45:00', controller_timeout_seconds=86400)
    batch = render_smoke_batch(bundle, remote_python=runtime_python, remote_root=repo).decode()
    batch = batch[:batch.rfind('\nexec ')] + '\n' + FLAGS + 'exec ' + shlex.join([
        runtime_python, '-I', '-B', str(repo / 'lab/round3_campaign/driver.py'), '--root', str(remote_root)]) + '\n'
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    bundle = write_control(prepared / 'control', bundle, batch.encode())
    row = dict(campaign=CAMPAIGN, source_sha256=source, remote_root=str(remote_root),
        runtime_python=runtime_python, controller_python=controller_python, ssh_alias='mlcloud-galvani',
        tasks={'infra': infra.as_dict(), 'bundle': bundle.as_dict()},
        required_remote_directories=[str(remote_root), str(remote_root / 'logs'),
            str(remote_root / 'control'), str(remote_root / 'infra-smoke'),
            str(remote_root / 'infra-smoke/logs'), str(remote_root / 'infra-smoke/control')],
        directory_mode='0700', runtime_metadata_probe='bounded allocated GPU/runtime check; zero Objective evaluations')
    save(prepared / 'deployment.json', row)
    return row


def control(prepared, kind):
    if kind not in ('infra', 'bundle'):
        raise ValueError('kind must be infra or bundle')
    deployment = read(prepared / 'deployment.json')
    directory = prepared / ('infra-smoke/control' if kind == 'infra' else 'control')
    spec = SlurmJobSpec.from_dict(read(directory / 'spec.json'))
    if (spec.as_dict() != deployment['tasks'][kind]
            or digest(directory / 'job.sbatch') != spec.script_sha256):
        raise ValueError('rendered control changed')
    return spec, deployment


def validate_infrastructure(prepared):
    prepared = Path(prepared).resolve()
    manifest, _ = approved(prepared)
    spec, deployment = control(prepared, 'infra')
    retained = prepared / 'retained/infra-smoke'
    result, outcome, identity, terminal = (read(retained / f'{name}.json')
                                          for name in ('result', 'outcome', 'identity', 'terminal'))
    validate_outcome(outcome, spec)
    job = outcome['job_id']
    if identity != spec.identity(job) or terminal != dict(spec.identity(job),
            schema='learn2design.slurm-terminal.v1', state='COMPLETED', exit_code='0:0',
            elapsed=outcome['elapsed'], result_sha256=outcome['result_sha256']):
        raise ValueError('infrastructure terminal identity differs')
    if (digest(retained / 'result.json') != outcome['result_sha256']
            or result.get('status') != 'success' or result.get('job_id') != job
            or result.get('task_id') != spec.task_id
            or result.get('schema') != 'learn2design.mlcloud-smoke.v1'
            or result.get('experiment') != spec.experiment
            or result['slurm']['nodes'] != '1' or result['slurm']['tasks'] != '1'
            or len(result['cuda_visible_devices']) != 1
            or result['gpu']['name'] != read(prepared / 'runtime-policy.json')['gpu_name']):
        raise ValueError('infrastructure result or GPU differs')
    metadata = read(retained / 'runtime-metadata.json')
    runtime = read(retained / 'runtime.json')
    policy = read(prepared / 'runtime-policy.json')
    check_runtime(runtime, dict(with_memory_request(policy, 8 * 1024**3), cpu_limit=2))
    if runtime['job_id'] != job or runtime['gpu_uuid'] != result['gpu']['uuid']:
        raise ValueError('infrastructure active runtime identity differs')
    if (metadata['runtime_policy_sha256'] != digest(prepared / 'runtime-policy.json')
            or metadata['packages'] != read(prepared / 'runtime-policy.json')['packages']
            or metadata['executable'] != deployment['runtime_python']
            or metadata['objective_evaluations'] != 0):
        raise ValueError('infrastructure runtime metadata differs')
    row = dict(status='validated', source_sha256=manifest['source_sha256'], job_id=job,
        files={str(p.relative_to(retained)): digest(p) for p in sorted(retained.rglob('*')) if p.is_file()})
    save(prepared / 'infrastructure-validation.json', row)
    return row


def observe(prepared, kind, *, action='run', observer_task_id=None, client_factory=MlcloudRemoteTaskClient,
            runner=run_resilient_task):
    prepared = Path(prepared).resolve()
    manifest, plan = approved(prepared)
    spec, deployment = control(prepared, kind)
    if spec.source_sha256 != manifest['source_sha256']:
        raise ValueError('control source differs')
    upload = read(prepared / 'uploaded.json')
    if (upload.get('source_sha256') != manifest['source_sha256']
            or upload.get('remote_root') != deployment['remote_root']
            or upload.get('control_hashes') != {
                name: row['script_sha256'] for name, row in deployment['tasks'].items()}):
        raise ValueError('staged source or controls differ')
    if kind == 'bundle':
        gate = read(prepared / 'infrastructure-validation.json')
        retained = prepared / 'retained/infra-smoke'
        if (gate['status'] != 'validated' or gate['source_sha256'] != manifest['source_sha256']
                or any(digest(retained / name) != sha for name, sha in gate['files'].items())):
            raise ValueError('bundle requires immutable validated infrastructure')
    remote = Path(deployment['remote_root'])
    task = build_remote_task(spec, remote_python=deployment['controller_python'],
        remote_repo=remote / 'repo', action=action, observer_task_id=observer_task_id)
    execution = prepared / 'execution'
    execution.mkdir(mode=0o700, exist_ok=True)
    intent = execution / f'{task.task_id}.json'
    if intent.exists():
        if read(intent) != task.as_dict():
            raise ValueError('existing observer task differs')
    else:
        if (kind == 'bundle' and action == 'run' and datetime.now(timezone.utc)
                >= datetime.fromisoformat(plan['schedule']['bundle_latest_start'])):
            raise ValueError('new bundle dispatch cutoff passed')
        save(intent, task.as_dict())
    client = client_factory(ssh_alias='mlcloud-galvani', expected_cluster='galvani',
        expected_user='gfh527', remote_python=deployment['controller_python'],
        remote_root=str(remote / 'repo'), task_root=str(remote / 'observer'),
        local_result=execution / f'{task.task_id}-outcome.json')
    return runner(client, task, validate=lambda row: validate_outcome(row, spec),
                  poll_seconds=15, recovery_seconds=300)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('render', 'validate-infra', 'observe'))
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--remote-root', type=Path)
    parser.add_argument('--runtime-python')
    parser.add_argument('--controller-python')
    parser.add_argument('--nonce-prefix')
    parser.add_argument('--kind', choices=('infra', 'bundle'))
    parser.add_argument('--controller-action', choices=('run', 'recover'), default='run')
    parser.add_argument('--observer-task-id')
    args = parser.parse_args()
    if args.action == 'render':
        if not all((args.remote_root, args.runtime_python, args.controller_python, args.nonce_prefix)):
            parser.error('render requires exact remote root, both Python paths and nonce prefix')
        result = render(args.prepared, remote_root=args.remote_root, runtime_python=args.runtime_python,
                        controller_python=args.controller_python, nonce_prefix=args.nonce_prefix)
    elif args.action == 'validate-infra':
        result = validate_infrastructure(args.prepared)
    else:
        if args.kind is None:
            parser.error('observe requires kind')
        result = observe(args.prepared, args.kind, action=args.controller_action,
                         observer_task_id=args.observer_task_id)
    print(json.dumps(result, indent=2))

"""Source-bound controls for independently allocated native/refinement lanes."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex

CAMPAIGN = 'NATIVE-REFINE-20260930'
METHODS = ('N', 'NR')
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/native-refine-20260930-1732')
PYTHON = '/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python'
IDENTITY = dict(cluster='galvani', user='gfh527', account='gehler',
                partition='a100-galvani', qos='normal')
KINDS = ('infra', 'mechanics-N', 'mechanics-NR', 'science-N', 'science-NR', 'analysis')
SECONDS = dict(infra=240, mechanics=1500, science=50400)
FLAGS = ('export XLA_PYTHON_CLIENT_PREALLOCATE=false JAX_ENABLE_X64=true\n'
         'export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4\n')
PROBE = '''import hashlib,importlib.metadata,importlib.util,json,os,pathlib,platform,socket,subprocess,sys
from datetime import datetime,timezone
def load(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module
policy_path,output,result_path=map(pathlib.Path,sys.argv[1:4])
task_id,experiment=sys.argv[4:6]
policy=json.loads(policy_path.read_text())
packages={name:importlib.metadata.version(name) for name in policy['packages']}
if packages != policy['packages']: raise ValueError('installed runtime packages differ')
save=load(policy_path.parent/'repo/lab/campaigns/durable_artifacts.py').write_json_durable_no_clobber
module=load(policy_path.parent/'repo/lab/round3_campaign/runtime.py')
infra_policy=dict(module.with_memory_request(policy,32*1024**3),cpu_limit=4)
runtime=module.capture(infra_policy)
save(output.with_name('runtime.json'),runtime)
module.check(runtime,infra_policy)
save(output,dict(packages=packages,python=platform.python_version(),executable=sys.executable,
    runtime_policy_sha256=hashlib.sha256(policy_path.read_bytes()).hexdigest(),objective_evaluations=0))
memory=subprocess.run(['nvidia-smi','--id='+runtime['gpu_pci'],
    '--query-gpu=memory.total','--format=csv,noheader,nounits'],
    capture_output=True,text=True,check=True,timeout=15).stdout.strip()
save(result_path,dict(schema='learn2design.mlcloud-smoke.v1',status='success',
    task_id=task_id,experiment=experiment,job_id=runtime['job_id'],
    slurm=dict(nodes=os.environ['SLURM_JOB_NUM_NODES'],tasks=os.environ['SLURM_NTASKS'],
        cpus_per_node=os.environ.get('SLURM_JOB_CPUS_PER_NODE')),
    cuda_visible_devices=runtime['cuda_visible_devices'].split(','),
    gpu=dict(name=runtime['gpu_name'],uuid=runtime['gpu_uuid'],memory_mib=int(memory),
        driver_version=runtime['driver_version']),host=socket.gethostname(),
    python=platform.python_version(),recorded_at=datetime.now(timezone.utc).isoformat()))
'''


def read(path):
    return json.loads(Path(path).read_text())


def save(path, row):
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
    write_json_durable_no_clobber(path, row)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_source(root):
    root = Path(root).resolve(strict=True)
    manifest = read(root / 'source-manifest.json')
    identity = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    if identity != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    required = {'plan.json', 'runtime-policy.json'}
    required.update(('repo/lab/campaigns/durable_artifacts.py',
                     'repo/lab/round3_campaign/runtime.py'))
    required.update(f'repo/lab/native_refine_overnight/{name}.py'
                    for name in ('driver', 'worker', 'validation', 'deployment', 'dispatch', 'analysis'))
    required.update(f'packages/{method}.zip' for method in METHODS)
    required.update(f'assignments/{stage}-{method}.json'
                    for stage in ('mechanics', 'O1', 'O2', 'O3') for method in METHODS)
    if not required <= manifest['files'].keys():
        raise ValueError('source manifest lacks native/refinement schedule files')
    for name, expected in manifest['files'].items():
        path = root / name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.resolve().is_relative_to(root) or digest(path) != expected):
            raise ValueError('frozen source differs: ' + name)
    return manifest


def validate_plan(plan):
    target = plan['target']
    if (plan['campaign'] != CAMPAIGN or target.get('ssh_alias') != 'mlcloud-galvani'
            or any(target.get(k) != v for k, v in IDENTITY.items())
            or target.get('remote_root') != str(REMOTE) or target.get('runtime_executable') != PYTHON):
        raise ValueError('exact Galvani deployment target differs')
    if (plan['resources'].get('max_concurrent_gpus') != 2
            or plan['resources'].get('max_allocated_gpu_seconds') != 104400):
        raise ValueError('authorized native/refinement GPU scope differs')
    if not plan['schedule'].get('science_latest_start'):
        raise ValueError('science admission cutoff is required')
    analysis = plan['analysis']
    expected = dict(partition='cpu-galvani', qos='normal', cpus=2,
                    memory='8G', time_limit='16:30:00')
    if any(analysis.get(k) != v for k, v in expected.items()):
        raise ValueError('exact independent CPU analysis target is required')
    return target


def location(kind):
    if kind == 'infra':
        return Path('infra-smoke')
    if kind == 'analysis':
        return Path('.')
    if kind not in KINDS:
        raise ValueError('unknown native/refinement control')
    return Path('lanes') / kind


def draft(kind, source, plan):
    from lab.campaigns.slurm_spec import SlurmJobSpec
    validate_plan(plan)
    directory = REMOTE / location(kind)
    analysis = kind == 'analysis'
    phase = kind.split('-')[0]
    resource = plan['analysis'] if analysis else dict(
        cpus=4, memory='32G', time_limit={240:'00:04:00', 1500:'00:25:00',
                                       50400:'14:00:00'}[SECONDS[phase]])
    nonce = REMOTE.name + '-' + kind.lower()
    result = directory / ('result.json' if kind == 'infra' else 'driver/complete.json')
    if analysis:
        result = REMOTE / 'analysis-results/complete.json'
    return SlurmJobSpec(task_id=nonce, experiment=CAMPAIGN, submission_nonce=nonce,
        job_name=nonce, **dict(IDENTITY, partition=resource['partition'], qos=resource['qos'])
        if analysis else IDENTITY, campaign_dir=directory,
        stdout_path=directory / 'logs/%j.out', stderr_path=directory / 'logs/%j.err',
        result_path=result, source_sha256=source, script_sha256='0'*64,
        nodes=1, tasks=1, gpus=0 if analysis else 1, cpus=resource['cpus'],
        memory=resource['memory'], time_limit=resource['time_limit'],
        controller_timeout_seconds=86400)


def render_batch(spec, kind, plan):
    from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
    repo = REMOTE / 'repo'
    batch = render_smoke_batch(spec, remote_python='/usr/bin/python3', remote_root=repo).decode()
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    if kind == 'infra':
        probe = shlex.join(['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
            '--gpus-per-task=1', '--gpu-bind=single:1', '--cpus-per-task=4', '--cpu-bind=threads',
            '--mem=32G', '--time=00:03:00', '--kill-on-bad-exit=1', '--wait=10', PYTHON,
            '-I', '-B', '-c', PROBE, str(REMOTE / 'runtime-policy.json'),
            str(REMOTE / 'infra-smoke/runtime-metadata.json'), str(spec.result_path),
            spec.task_id, spec.experiment])
        batch = batch[:batch.rfind('\nexec ')] + '\n' + FLAGS + 'exec ' + probe + '\n'
    else:
        script = 'analysis.py' if kind == 'analysis' else 'driver.py'
        command = [PYTHON, '-I', '-B', str(repo / 'lab/native_refine_overnight' / script),
                   '--root', str(REMOTE)]
        if kind != 'analysis':
            phase, method = kind.split('-')
            command.extend(['--method', method, '--stage', phase])
        flags = FLAGS.replace('=4', '=2') + 'export CUDA_VISIBLE_DEVICES=\n' if kind == 'analysis' else FLAGS
        batch = batch[:batch.rfind('\nexec ')] + '\n' + flags + 'exec ' + shlex.join(command) + '\n'
    return batch.encode()


def prepare_controls(local_output, source_hash, plan):
    from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber as save_bytes
    output = Path(local_output).resolve(strict=True)
    validate_plan(plan)
    if verify_source(output)['source_sha256'] != source_hash:
        raise ValueError('control source differs from frozen source')
    if read(output / 'plan.json') != plan:
        raise ValueError('control plan differs from frozen plan')
    tasks, hashes, directories = {}, {}, set()
    for kind in KINDS:
        spec = draft(kind, source_hash, plan)
        batch = render_batch(spec, kind, plan)
        spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
        spec.validate()
        control = output / location(kind) / 'control'
        control.mkdir(parents=True, mode=0o700, exist_ok=False)
        save_bytes(control / 'job.sbatch', batch)
        save(control / 'spec.json', spec.as_dict())
        tasks[kind] = spec.as_dict()
        hashes[kind] = dict(spec_sha256=digest(control / 'spec.json'), script_sha256=spec.script_sha256)
        directories.update((str(spec.campaign_dir), str(spec.stdout_path.parent), str(spec.campaign_dir/'control')))
    total = SECONDS['infra'] + 2*SECONDS['mechanics'] + 2*SECONDS['science']
    if total != 104040 or total > plan['resources']['max_allocated_gpu_seconds']:
        raise ValueError('GPU allocation cap differs')
    row = dict(campaign=CAMPAIGN, source_sha256=source_hash, remote_root=str(REMOTE),
        tasks=tasks, control_hashes=hashes, allocated_gpu_seconds=total,
        required_remote_directories=sorted(directories),
        independent_science_lanes=list(METHODS), automatic_retries=False)
    save(output / 'deployment.json', row)
    return row


def controls(root):
    from lab.campaigns.slurm_spec import SlurmJobSpec
    manifest, plan = verify_source(root), read(root / 'plan.json')
    validate_plan(plan)
    authority = read(root / 'authorization.json')
    expected = dict(campaign=CAMPAIGN, source_sha256=manifest['source_sha256'], authorized=True,
        methods=list(METHODS), max_concurrent_gpus=2, max_allocated_gpu_seconds=104400)
    if any(authority.get(k) != v for k, v in expected.items()):
        raise ValueError('source-bound launch authorization differs')
    deployment = read(root / 'deployment.json')
    if (deployment.get('source_sha256') != manifest['source_sha256']
            or set(deployment['tasks']) != set(KINDS) or deployment.get('allocated_gpu_seconds') != 104040):
        raise ValueError('deployment identity or scope differs')
    specs = {}
    for kind in KINDS:
        directory = root / location(kind) / 'control'
        spec = SlurmJobSpec.from_dict(read(directory / 'spec.json'))
        batch = render_batch(draft(kind, manifest['source_sha256'], plan), kind, plan)
        expected_spec = replace(draft(kind, manifest['source_sha256'], plan),
                                script_sha256=hashlib.sha256(batch).hexdigest())
        if (spec != expected_spec or spec.as_dict() != deployment['tasks'][kind]
                or digest(directory / 'job.sbatch') != spec.script_sha256
                or deployment['control_hashes'][kind] != dict(
                    spec_sha256=digest(directory / 'spec.json'), script_sha256=spec.script_sha256)):
            raise ValueError('immutable control differs: ' + kind)
        specs[kind] = spec
    return manifest, plan, specs

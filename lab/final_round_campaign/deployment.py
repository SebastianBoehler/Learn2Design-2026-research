"""Exact source, resource and held-submit controls for four autonomous lanes."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex

CAMPAIGN = 'FINAL-FOUR-20261001'
METHODS = ('N', 'SG', 'B')
LANES = ('N', 'SG', 'B', 'R2')
KINDS = ('manager', 'infra', *LANES)
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/final-four-20261001-0940')
PYTHON = '/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python'
IDENTITY = dict(cluster='galvani', user='gfh527', account='gehler',
                partition='a100-galvani', qos='normal')
LANE_SECONDS = 68700
ALLOCATION_SECONDS = 275040
FLAGS = ('export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
         'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
         'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
         'unset XLA_PYTHON_CLIENT_PREALLOCATE\n')


def read(path):
    return json.loads(Path(path).read_text())


def save(path, row):
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
    write_json_durable_no_clobber(path, row)


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def location(kind):
    if kind == 'manager':
        return Path('manager')
    if kind == 'infra':
        return Path('infra-smoke')
    if kind not in LANES:
        raise ValueError('unknown final-round lane')
    return Path('lanes') / kind


def validate_plan(plan):
    target = plan['target']
    if (plan['campaign'] != CAMPAIGN or target.get('ssh_alias') != 'mlcloud-galvani'
            or any(target.get(k) != v for k, v in IDENTITY.items())
            or target.get('remote_root') != str(REMOTE)
            or target.get('runtime_executable') != PYTHON):
        raise ValueError('frozen Galvani target differs')
    if (plan['resources'] != dict(max_concurrent_gpus=4, approved_gpu_seconds=288000,
            max_allocated_gpu_seconds=ALLOCATION_SECONDS, lane_allocation_seconds=LANE_SECONDS,
            infrastructure_allocation_seconds=240, cpus_per_lane=4, memory_per_lane='32G',
            controller_cpus=1, controller_memory='4G', controller_allocation_seconds=86400)
            or set(plan['lanes']) != set(LANES)):
        raise ValueError('four-lane authorized resource envelope differs')
    expected = ['J1', 'J2', 'J3', 'J4']
    panel = {row['case']:row for row in plan['panel']}
    seen = []
    for lane in LANES:
        sequence = plan['lanes'][lane]['sequence']
        rows = [plan['assignments'][arm] for arm in sequence]
        seen.extend(sequence)
        qualification = [r for r in rows if r['qualification']]
        science = [r for r in rows if not r['qualification']]
        if (len(science) != 4 or len(qualification) != (2 if lane == 'R2' else 1)
                or any(not r['qualification'] for r in rows[:len(qualification)])
                or any(r['budget_seconds'] != 14400 for r in rows)
                or any(r['stop_seconds'] != 14400 or r['participant_runtime_cap_seconds'] != 16200
                       or r['validation_runtime_cap_seconds'] != 600 for r in science)
                or sum(r['participant_runtime_cap_seconds'] + r['validation_runtime_cap_seconds']
                       for r in rows) != LANE_SECONDS):
            raise ValueError('lane sequence or full horizon differs: ' + lane)
        for row in science:
            base = panel[row['case']]
            if (any(row[k] != base[k] for k in ('base_hash','topology_seed'))
                    or lane != 'R2' and row['optimizer_seed'] != base['optimizer_seed']):
                raise ValueError('frozen common physical base or seed differs')
        if lane != 'R2':
            if [r['case'] for r in science] != expected or any(r['method'] != lane for r in rows):
                raise ValueError('primary pairing differs: ' + lane)
        elif [(r['method'], r['case'], r['optimizer_seed']) for r in science] != [
                ('N', 'J1', 201002), ('SG', 'J1', 201002),
                ('SG', 'J2', 201003), ('N', 'J2', 201003)]:
            raise ValueError('predeclared seed replication differs')
    if len(seen) != len(set(seen)) or set(seen) != set(plan['assignments']):
        raise ValueError('duplicate or unassigned arm in campaign')
    if plan['packages']['N'] != '3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96':
        raise ValueError('submitted comparator identity differs')
    if (plan['schedule']['allocation_latest_start'] != '2026-10-01T11:55:00+00:00'
            or plan['schedule']['finish_by'] != '2026-10-02T07:00:00+00:00'
            or plan['schedule']['cluster_validation_finish_by'] != plan['schedule']['finish_by']):
        raise ValueError('full-run admission window differs')
    authority = plan['authority']
    if not (authority['launch_authorized'] and authority['resource_cap_approved']
            and authority['cloud_inspection_authorized'] and not authority['submission_upload_authorized']
            and authority['no_automatic_retries_or_replacements']):
        raise ValueError('current campaign authorization missing')
    return target


def verify_source(root):
    root = Path(root).resolve(strict=True)
    manifest = read(root / 'source-manifest.json')
    identity = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    if identity != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    required = {'plan.json', 'runtime-policy.json', 'context-receipt.json'}
    required.update(f'repo/lab/final_round_campaign/{name}.py'
                    for name in ('driver', 'worker', 'validation', 'deployment', 'infra', 'dispatch', 'manager'))
    required.update(f'packages/{method}.zip' for method in METHODS)
    if not required <= manifest['files'].keys():
        raise ValueError('incomplete frozen source closure')
    for name, expected in manifest['files'].items():
        path = root / name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.resolve().is_relative_to(root) or digest(path) != expected):
            raise ValueError('source differs: ' + name)
    return manifest


def draft(kind, source, plan):
    from lab.campaigns.slurm_spec import SlurmJobSpec
    validate_plan(plan)
    directory = REMOTE / location(kind)
    nonce = REMOTE.name + '-' + kind.lower()
    return SlurmJobSpec(task_id=nonce, experiment=CAMPAIGN, submission_nonce=nonce,
        job_name=nonce, **IDENTITY, campaign_dir=directory,
        stdout_path=directory / 'logs/%j.out', stderr_path=directory / 'logs/%j.err',
        result_path=directory / ('result.json' if kind == 'infra' else 'driver/complete.json'),
        source_sha256=source, script_sha256='0'*64, nodes=1, tasks=1,
        gpus=0 if kind == 'manager' else 1, cpus=1 if kind == 'manager' else 4,
        memory='4G' if kind == 'manager' else '32G',
        time_limit={'infra':'00:04:00', 'manager':'24:00:00'}.get(kind,'19:05:00'),
        controller_timeout_seconds=90000 if kind == 'manager' else 86400)


def render_batch(spec, kind, plan):
    from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
    repo = REMOTE / 'repo'
    batch = render_smoke_batch(spec, remote_python='/usr/bin/python3', remote_root=repo).decode()
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    if kind in LANES:
        # Galvani's live clock is Europe/Berlin; the full fixed time limit applies.
        # No time-min permits backfill to shorten the registered horizon.
        batch = batch.replace('#SBATCH --no-requeue',
            '#SBATCH --deadline=2026-10-02T09:00:00\n#SBATCH --no-requeue',1)
    elif kind == 'infra':
        batch = batch.replace('#SBATCH --no-requeue',
            '#SBATCH --deadline=2026-10-01T13:50:00\n#SBATCH --no-requeue',1)
    if kind == 'manager':
        command = ['/usr/bin/python3','-I','-B',str(repo/'lab/final_round_campaign/manager.py'),
                   '--root',str(REMOTE)]
    elif kind == 'infra':
        command = ['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
            '--gpus-per-task=1', '--gpu-bind=single:1', '--cpus-per-task=4', '--cpu-bind=threads',
            '--mem=32G', '--time=00:03:00', '--kill-on-bad-exit=1', '--wait=10', PYTHON,
            '-I', '-B', str(repo / 'lab/final_round_campaign/infra.py'), '--root', str(REMOTE)]
    else:
        command = [PYTHON, '-I', '-B', str(repo / 'lab/final_round_campaign/driver.py'),
                   '--root', str(REMOTE), '--lane', kind]
    flags = FLAGS.replace('=4','=1')+'export CUDA_VISIBLE_DEVICES=\n' if kind == 'manager' else FLAGS
    return (batch[:batch.rfind('\nexec ')] + '\n' + flags + 'exec ' + shlex.join(command) + '\n').encode()


def prepare_controls(output, source, plan):
    from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber
    output = Path(output).resolve(strict=True)
    if verify_source(output)['source_sha256'] != source or read(output / 'plan.json') != plan:
        raise ValueError('control source differs')
    tasks, hashes, directories = {}, {}, set()
    for kind in KINDS:
        spec = draft(kind, source, plan)
        batch = render_batch(spec, kind, plan)
        spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
        spec.validate()
        control = output / location(kind) / 'control'
        control.mkdir(parents=True, mode=0o700, exist_ok=False)
        write_bytes_durable_no_clobber(control / 'job.sbatch', batch)
        save(control / 'spec.json', spec.as_dict())
        tasks[kind] = spec.as_dict()
        hashes[kind] = dict(spec_sha256=digest(control / 'spec.json'), script_sha256=spec.script_sha256)
        directories.update(str(p) for p in (spec.campaign_dir, spec.stdout_path.parent,
                                           spec.campaign_dir / 'control'))
    row = dict(campaign=CAMPAIGN, source_sha256=source, remote_root=str(REMOTE),
        tasks=tasks, control_hashes=hashes, allocated_gpu_seconds=ALLOCATION_SECONDS,
        required_remote_directories=sorted(directories), automatic_retries=False)
    save(output / 'deployment.json', row)
    return row


def controls(root):
    from lab.campaigns.slurm_spec import SlurmJobSpec
    manifest, plan = verify_source(root), read(root / 'plan.json')
    validate_plan(plan)
    source = manifest['source_sha256']
    expected = dict(campaign=CAMPAIGN, source_sha256=source, authorized=True,
                    methods=list(METHODS), max_concurrent_gpus=4,
                    max_allocated_gpu_seconds=ALLOCATION_SECONDS)
    authority, deployment = read(root / 'authorization.json'), read(root / 'deployment.json')
    if any(authority.get(k) != v for k, v in expected.items()):
        raise ValueError('source-bound authorization differs')
    if (deployment.get('source_sha256') != source or set(deployment['tasks']) != set(KINDS)
            or deployment.get('allocated_gpu_seconds') != ALLOCATION_SECONDS):
        raise ValueError('deployment scope differs')
    specs = {}
    for kind in KINDS:
        directory = root / location(kind) / 'control'
        spec = SlurmJobSpec.from_dict(read(directory / 'spec.json'))
        batch = render_batch(draft(kind, source, plan), kind, plan)
        expected_spec = replace(draft(kind, source, plan), script_sha256=hashlib.sha256(batch).hexdigest())
        if (spec != expected_spec or spec.as_dict() != deployment['tasks'][kind]
                or digest(directory / 'job.sbatch') != spec.script_sha256
                or deployment['control_hashes'][kind] != dict(
                    spec_sha256=digest(directory / 'spec.json'), script_sha256=spec.script_sha256)):
            raise ValueError('immutable control differs: ' + kind)
        specs[kind] = spec
    return manifest, plan, specs

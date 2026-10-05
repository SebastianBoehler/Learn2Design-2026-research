"""Fixed three-batch Slurm contract; reviewed proposals cannot launch themselves."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex

from lab.final_round_campaign.deployment import PYTHON, IDENTITY, FLAGS, digest, read, save
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch

CAMPAIGN = 'OCTOBER2-20261002'
METHODS = ('N', 'SG', 'NP')
LANES = ('N', 'SG', 'NP', 'R2')
KINDS = ('manager', 'infra', *LANES)
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october2-20261002-four')
LANE_SECONDS = 51900
ALLOCATION_SECONDS = 3*LANE_SECONDS+(54900 if len(LANES)==4 else 0)+240


def location(kind):
    if kind == 'manager':
        return Path('manager')
    if kind == 'infra':
        return Path('infra-smoke')
    if kind not in LANES:
        raise ValueError('unknown October 2 lane')
    return Path('lanes') / kind


def validate_plan(plan):
    if (plan['campaign'] != CAMPAIGN or plan['target'] != dict(IDENTITY,
            ssh_alias='mlcloud-galvani', remote_root=str(REMOTE), runtime_executable=PYTHON)
            or tuple(plan['lanes']) != LANES):
        raise ValueError('frozen October 2 target/lanes differ')
    resources = plan['resources']
    if (resources['max_concurrent_gpus'] != len(LANES)
            or resources['max_allocated_gpu_seconds'] != ALLOCATION_SECONDS
            or resources['lane_allocation_seconds'] != {k:(54900 if k=='R2' else LANE_SECONDS) for k in LANES}
            or resources['proposed_cap_gpu_seconds'] < ALLOCATION_SECONDS):
        raise ValueError('three-batch resource envelope differs')
    if plan['automatic_retries'] != 0 or plan['automatic_replacements'] != 0:
        raise ValueError('automatic expansion forbidden')
    seen = []
    panel = {row['case']:row for row in plan['panel']}
    for lane, item in plan['lanes'].items():
        sequence = item['sequence']
        seen.extend(sequence)
        rows = [plan['assignments'][arm] for arm in sequence]
        qualification = [r for r in rows if r['qualification']]
        science = [r for r in rows if not r['qualification']]
        if (rows != qualification+science or len(science) != 3
                or len(qualification) != (3 if lane == 'R2' else 1)
                or sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds']
                       for r in rows) != (54900 if lane=='R2' else LANE_SECONDS)
                or any(r['budget_seconds'] != 14400 for r in rows)):
            raise ValueError('own three-batch sequence differs')
        if any(r['stop_seconds'] != 14400 or r['participant_runtime_cap_seconds'] != 16200
               or r['validation_runtime_cap_seconds'] != 600 for r in science):
            raise ValueError('complete science horizon differs')
        for row in rows:
            if row['package_sha256'] != plan['packages'][row['method']]:
                raise ValueError('package binding differs')
        for row in science:
            base = panel[row['case']]
            if any(row[k] != base[k] for k in ('base_hash','topology_seed')):
                raise ValueError('physical base differs')
        if lane == 'R2':
            if [(r['case'],r['method'],r['optimizer_seed']) for r in science] != [
                    ('J2','N',401003),('J2','NP',401003),('J2','SG',401003)]:
                raise ValueError('complete paired replication differs')
        elif ([r['case'] for r in science] != ['J2','K2','K3']
              or any(r['method'] != lane for r in rows)
              or any(r['optimizer_seed'] != panel[r['case']]['optimizer_seed'] for r in science)):
            raise ValueError('primary pairing differs')
    if len(seen) != len(set(seen)) or set(seen) != set(plan['assignments']):
        raise ValueError('duplicate/missing assignment')
    if plan['packages']['N'] != '3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96':
        raise ValueError('submitted N differs')
    from datetime import datetime
    schedule = plan['schedule']
    start = datetime.fromisoformat(schedule['allocation_latest_start'])
    finish = datetime.fromisoformat(schedule['cluster_validation_finish_by'])
    if start.tzinfo is None or finish.tzinfo is None or (finish-start).total_seconds() != LANE_SECONDS:
        raise ValueError('complete lane admission allowance differs')
    for lane,item in plan['lanes'].items():
        admitted = datetime.fromisoformat(item['allocation_latest_start'])
        if (finish-admitted).total_seconds() != item['allocation_seconds']:
            raise ValueError('own lane admission allowance differs')


def verify_source(root):
    root = Path(root).resolve(strict=True)
    manifest = read(root/'source-manifest.json')
    if hashlib.sha256(json.dumps(manifest['files'],sort_keys=True).encode()).hexdigest() != manifest['source_sha256']:
        raise ValueError('source identity differs')
    for name, expected in manifest['files'].items():
        path = root/name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.resolve().is_relative_to(root) or digest(path) != expected):
            raise ValueError('frozen source differs: '+name)
    return manifest


def draft(kind, source, plan):
    directory = REMOTE/location(kind)
    nonce = REMOTE.name+'-'+kind.lower()
    return SlurmJobSpec(task_id=nonce,experiment=CAMPAIGN,submission_nonce=nonce,job_name=nonce,
        **IDENTITY,campaign_dir=directory,stdout_path=directory/'logs/%j.out',
        stderr_path=directory/'logs/%j.err',result_path=directory/('result.json' if kind=='infra' else 'driver/complete.json'),
        source_sha256=source,script_sha256='0'*64,nodes=1,tasks=1,gpus=0 if kind=='manager' else 1,
        cpus=1 if kind=='manager' else 4,memory='4G' if kind=='manager' else '32G',
        time_limit={'manager':'17:00:00','infra':'00:04:00','R2':'15:15:00'}.get(kind,'14:25:00'),
        controller_timeout_seconds=63000)


def render_batch(spec, kind, plan):
    repo = REMOTE/'repo'
    batch = render_smoke_batch(spec,remote_python='/usr/bin/python3',remote_root=repo).decode()
    deadline = plan['schedule']['cluster_validation_finish_by_berlin'][:19]
    directives = '#SBATCH --no-requeue\n'
    if kind in LANES:
        directives += '#SBATCH --deadline='+deadline+'\n'
    batch = batch.replace('set -euo pipefail',directives+'set -euo pipefail',1)
    script = 'driver' if kind in LANES else kind
    command = [PYTHON if kind!='manager' else '/usr/bin/python3','-I','-B',
               str(repo/f'lab/october2_campaign/{script}.py'),'--root',str(REMOTE)]
    if kind in LANES:
        command += ['--lane',kind]
    if kind=='infra':
        command = ['srun','--exclusive','--exact','--nodes=1','--ntasks=1','--gpus-per-task=1',
                   '--gpu-bind=single:1','--cpus-per-task=4','--cpu-bind=threads','--mem=32G',
                   '--time=00:03:00','--kill-on-bad-exit=1','--wait=10',*command]
    flags = FLAGS.replace('=4','=1')+'export CUDA_VISIBLE_DEVICES=\n' if kind=='manager' else FLAGS
    return (batch[:batch.rfind('\nexec ')]+ '\n'+flags+'exec '+shlex.join(command)+'\n').encode()


def prepare_controls(output, source, plan):
    output = Path(output).resolve(strict=True)
    validate_plan(plan)
    if verify_source(output)['source_sha256'] != source:
        raise ValueError('source closure differs')
    tasks, hashes, dirs = {}, {}, set()
    for kind in KINDS:
        spec = draft(kind,source,plan)
        batch = render_batch(spec,kind,plan)
        spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
        spec.validate()
        control = output/location(kind)/'control'
        control.mkdir(parents=True,mode=0o700)
        (control/'job.sbatch').write_bytes(batch)
        save(control/'spec.json',spec.as_dict())
        tasks[kind] = spec.as_dict()
        hashes[kind] = dict(spec_sha256=digest(control/'spec.json'),script_sha256=spec.script_sha256)
        dirs.update(str(p) for p in (spec.campaign_dir,spec.stdout_path.parent,control))
    row = dict(campaign=CAMPAIGN,source_sha256=source,remote_root=str(REMOTE),tasks=tasks,
               control_hashes=hashes,allocated_gpu_seconds=ALLOCATION_SECONDS)
    save(output/'deployment.json',row)
    return row


def controls(root):
    manifest = verify_source(root)
    plan = read(Path(root)/'plan.json')
    validate_plan(plan)
    source = manifest['source_sha256']
    authorization = read(Path(root)/'authorization.json')
    expected = dict(campaign=CAMPAIGN,source_sha256=source,authorized=True,
                    max_concurrent_gpus=len(LANES),max_allocated_gpu_seconds=ALLOCATION_SECONDS,
                    approved_cap_gpu_seconds=plan['resources']['proposed_cap_gpu_seconds'])
    if any(authorization.get(k) != v for k,v in expected.items()):
        raise ValueError('fresh explicit campaign/cap authorization missing')
    deployment = read(Path(root)/'deployment.json')
    if deployment['source_sha256'] != source or set(deployment['tasks']) != set(KINDS):
        raise ValueError('deployment source/scope differs')
    specs = {}
    for kind in KINDS:
        directory = Path(root)/location(kind)/'control'
        spec = SlurmJobSpec.from_dict(read(directory/'spec.json'))
        batch = render_batch(draft(kind,source,plan),kind,plan)
        expected_spec = replace(draft(kind,source,plan),script_sha256=hashlib.sha256(batch).hexdigest())
        if (spec != expected_spec or spec.as_dict() != deployment['tasks'][kind]
                or digest(directory/'job.sbatch') != spec.script_sha256):
            raise ValueError('immutable task control differs')
        specs[kind] = spec
    return manifest, plan, specs

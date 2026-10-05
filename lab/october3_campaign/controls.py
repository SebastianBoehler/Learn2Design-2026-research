"""Source-bound held-submit specifications for every scheduled wave."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from .contract import (CAMPAIGN, REMOTE, IDENTITY, PYTHON, FLAGS, KINDS,
                       GPU_SECONDS, location, validate_plan, read, save, digest)


def verify_source(root):
    root = Path(root).resolve(strict=True)
    manifest = read(root/'source-manifest.json')
    if hashlib.sha256(json.dumps(manifest['files'],sort_keys=True).encode()).hexdigest() != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    required = {'plan.json','runtime-policy.json','context-receipt.json'}
    required.update('repo/lab/october3_campaign/'+n+'.py' for n in
                    ('contract','controls','driver','manager','infra','submit','launch','prepare'))
    required.update('packages/'+m+'.zip' for m in ('N','SG','NP'))
    if not required <= manifest['files'].keys():
        raise ValueError('incomplete execution closure')
    for name, expected in manifest['files'].items():
        path = root/name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.resolve().is_relative_to(root) or digest(path) != expected):
            raise ValueError('frozen source differs: '+name)
    return manifest


def draft(kind, source, plan):
    wave, role = kind.split('-')
    directory = REMOTE/location(kind)
    nonce = REMOTE.name+'-'+kind.lower()
    seconds = 172800 if role == 'manager' else (240 if role == 'infra' else
                         plan['waves'][wave]['slots'][role]['allocation_seconds'])
    clock = f'{seconds//3600:02}:{seconds%3600//60:02}:{seconds%60:02}'
    return SlurmJobSpec(task_id=nonce,experiment=CAMPAIGN,submission_nonce=nonce,
        job_name=nonce,**IDENTITY,campaign_dir=directory,stdout_path=directory/'logs/%j.out',
        stderr_path=directory/'logs/%j.err',result_path=directory/(
            'result.json' if role=='infra' else 'driver/complete.json'),source_sha256=source,
        script_sha256='0'*64,nodes=1,tasks=1,gpus=0 if role=='manager' else 1,
        cpus=1 if role=='manager' else 4,memory='4G' if role=='manager' else '32G',
        time_limit=clock,controller_timeout_seconds=259200)


def render_batch(spec, kind, plan):
    wave, role = kind.split('-')
    repo = REMOTE/'repo'
    batch = render_smoke_batch(spec,remote_python='/usr/bin/python3',remote_root=repo).decode()
    directives = '#SBATCH --no-requeue\n'
    if role == 'manager':
        directives += '#SBATCH --begin='+plan['waves'][wave]['manager_begin']+'\n'
    else:
        directives += '#SBATCH --exclude=galvani-cn213\n'
        directives += '#SBATCH --deadline='+plan['waves'][wave]['finish_by'][:19]+'\n'
    batch = batch.replace('set -euo pipefail',directives+'set -euo pipefail',1)
    if role == 'infra':
        command = ['srun','--exclusive','--exact','--nodes=1','--ntasks=1',
            '--gpus-per-task=1','--gpu-bind=none','--cpus-per-task=4','--cpu-bind=threads',
            '--mem=32G','--time=00:03:00','--kill-on-bad-exit=1','--wait=10',PYTHON,
            '-I','-B',str(repo/'lab/october3_campaign/manager.py'),'--root',str(REMOTE),
            '--wave',wave,'--infra']
    else:
        script = 'manager' if role=='manager' else 'driver'
        command = ['/usr/bin/python3' if role=='manager' else PYTHON,'-I','-B',
            str(repo/f'lab/october3_campaign/{script}.py'),'--root',str(REMOTE),'--wave',wave]
        if role != 'manager':
            command += ['--slot',role]
    flags = FLAGS.replace('=4','=1')+'export CUDA_VISIBLE_DEVICES=\n' if role=='manager' else FLAGS
    return (batch[:batch.rfind('\nexec ')]+ '\n'+flags+'exec '+shlex.join(command)+'\n').encode()


def prepare_controls(root, source, plan):
    validate_plan(plan)
    tasks = {}
    for kind in KINDS:
        spec = draft(kind,source,plan)
        batch = render_batch(spec,kind,plan)
        spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
        spec.validate()
        directory = root/location(kind)/'control'
        directory.mkdir(mode=0o700,parents=True,exist_ok=False)
        (directory/'job.sbatch').write_bytes(batch)
        save(directory/'spec.json',spec.as_dict())
        tasks[kind] = spec.as_dict()
    save(root/'deployment.json',dict(source_sha256=source,tasks=tasks,
                                    allocated_gpu_seconds=GPU_SECONDS))


def controls(root):
    root = Path(root)
    manifest,plan = verify_source(root),read(root/'plan.json')
    validate_plan(plan)
    source = manifest['source_sha256']
    if read(root/'authorization.json') != dict(campaign=CAMPAIGN,source_sha256=source,
        authorized=True,max_concurrent_gpus=4,max_allocated_gpu_seconds=GPU_SECONDS):
        raise ValueError('source-bound user authority differs')
    deployment = read(root/'deployment.json')
    if (deployment['source_sha256'] != source or set(deployment['tasks']) != set(KINDS)
            or deployment['allocated_gpu_seconds'] != GPU_SECONDS):
        raise ValueError('deployment scope differs')
    specs = {}
    for kind in KINDS:
        directory = root/location(kind)/'control'
        spec = draft(kind,source,plan)
        batch = render_batch(spec,kind,plan)
        spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
        if (read(directory/'spec.json') != spec.as_dict() or
                deployment['tasks'][kind] != spec.as_dict() or
                digest(directory/'job.sbatch') != spec.script_sha256):
            raise ValueError('immutable control differs: '+kind)
        specs[kind] = spec
    return manifest,plan,specs

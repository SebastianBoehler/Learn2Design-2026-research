"""Exact finite allocations; four first-wave workers and two conditional pairs."""
from dataclasses import replace
import hashlib
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from .protocol import SCIENCE_LIMIT,FOLLOWUP_LIMIT,EXPERIMENT


def prepare(local,remote,name,source,python,lane=None,parents=()):
    gate=lane is None
    if gate and (len(parents)!=4 or len(set(parents))!=4 or any(not str(p).isdigit() for p in parents)):
        raise ValueError('batch gate requires four exact distinct jobs')
    if not gate and (type(lane) is not int or not 0<=lane<6 or parents):
        raise ValueError('invalid scientific lane')
    campaign=remote/('batch-gate' if gate else f'lane-{lane}')
    spec=SlurmJobSpec(task_id=name,experiment=EXPERIMENT,submission_nonce=name,
        cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
        job_name=name,campaign_dir=campaign,stdout_path=campaign/'logs/%j.out',
        stderr_path=campaign/'logs/%j.err',result_path=campaign/'result.json',
        source_sha256=source,script_sha256='0'*64,nodes=1,tasks=1,gpus=1,
        cpus=2 if gate else 4,memory='8G' if gate else '32G',
        time_limit='00:05:00' if gate else SCIENCE_LIMIT if lane<4 else FOLLOWUP_LIMIT,
        controller_timeout_seconds=86400)
    batch=render_smoke_batch(spec,remote_python=python,remote_root=remote/'repo').decode()
    command=[python,'-m','lab.proposal_followup.coordinator','--root',str(remote)]
    command+=['--gate'] if gate else ['--lane',str(lane)]
    batch=batch[:batch.rfind('exec ')]+(
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign/"mpl-cache"))}\nexec '+shlex.join(command)+'\n')
    directives='#SBATCH --kill-on-invalid-dep=yes\n#SBATCH --deadline=2026-09-22T03:00:00\n'
    if gate:directives+='#SBATCH --dependency=afterany:'+':'.join(parents)+'\n'
    batch=batch.replace('set -euo pipefail',directives+'set -euo pipefail',1).encode()
    spec=replace(spec,script_sha256=hashlib.sha256(batch).hexdigest());spec.validate()
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    (local/'job.sbatch').write_bytes(batch);frozen(local/'spec.json',spec.as_dict())
    return spec


def smoke_plan(local,**kwargs):
    # Queue waiting can exceed the smoke's GPU runtime; these are separate limits.
    from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
    from lab.campaigns.durable_json import write_json_durable as save
    spec=replace(prepare_smoke_plan(local,**kwargs),controller_timeout_seconds=86400)
    spec.validate();save(local/'spec.json',spec.as_dict())
    return spec

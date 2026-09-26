"""Frozen per-arm resources and a strict latest scored-start boundary."""
from dataclasses import replace
import hashlib
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.architecture_repair.plan import smoke_plan
from .protocol import assignment, EXPERIMENT, DEADLINE_UTC


def prepare(local, remote, name, source, python, index, pilot=False):
    assignment(index)
    if pilot and index>=3:
        raise ValueError('unregistered pilot')
    campaign = remote / (f'pilot-{index}' if pilot else f'lane-{index}')
    spec=SlurmJobSpec(task_id=name,experiment=EXPERIMENT+('-PILOT' if pilot else ''),
        submission_nonce=name,cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',job_name=name,campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out',stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'result.json',source_sha256=source,script_sha256='0'*64,
        nodes=1,tasks=1,gpus=1,cpus=4,memory='32G',
        time_limit='00:25:00' if pilot else '04:35:00',controller_timeout_seconds=172800)
    batch=render_smoke_batch(spec,remote_python=python,remote_root=remote/'repo').decode()
    command=[python,'-m','lab.flight_search.coordinator','--root',str(remote),'--index',str(index)]
    if pilot:command.append('--pilot')
    batch=batch[:batch.rfind('exec ')]+(
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign/"mpl-cache"))}\n'
        'exec '+shlex.join(command)+'\n')
    batch=batch.replace('set -euo pipefail',
        '#SBATCH --kill-on-invalid-dep=yes\nset -euo pipefail',1).encode()
    spec=replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    (local/'job.sbatch').write_bytes(batch)
    frozen(local/'spec.json',spec.as_dict())
    return spec

"""Three science allocations and lane-specific infrastructure dependencies."""
from dataclasses import replace
import hashlib
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.proposal_followup.plan import smoke_plan
from .protocol import SCIENCE_LIMIT,FOLLOWUP_LIMIT,EXPERIMENT,lane_indices


def prepare(local,remote,name,source,python,lane):
    lane_indices(lane)
    campaign=remote/f'lane-{lane}'
    spec=SlurmJobSpec(task_id=name,experiment=EXPERIMENT,submission_nonce=name,
        cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
        job_name=name,campaign_dir=campaign,stdout_path=campaign/'logs/%j.out',
        stderr_path=campaign/'logs/%j.err',result_path=campaign/'result.json',
        source_sha256=source,script_sha256='0'*64,nodes=1,tasks=1,gpus=1,
        cpus=4,memory='32G',time_limit=FOLLOWUP_LIMIT if lane==0 else SCIENCE_LIMIT,
        controller_timeout_seconds=86400)
    batch=render_smoke_batch(spec,remote_python=python,remote_root=remote/'repo').decode()
    command=[python,'-m','lab.fixed_replication.coordinator','--root',str(remote),'--lane',str(lane)]
    batch=batch[:batch.rfind('exec ')]+(
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign/"mpl-cache"))}\nexec '+shlex.join(command)+'\n')
    batch=batch.replace('set -euo pipefail',
        '#SBATCH --kill-on-invalid-dep=yes\n#SBATCH --deadline=2026-09-22T06:00:00\nset -euo pipefail',1).encode()
    spec=replace(spec,script_sha256=hashlib.sha256(batch).hexdigest());spec.validate()
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    (local/'job.sbatch').write_bytes(batch);frozen(local/'spec.json',spec.as_dict())
    return spec

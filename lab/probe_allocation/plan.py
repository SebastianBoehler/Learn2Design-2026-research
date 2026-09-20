"""A source-bound two-GPU batch running the complete finite campaign."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber,write_json_durable_no_clobber
from lab.campaigns.slurm_spec import SlurmJobSpec
from .protocol import PREFIX


def prepare_plan(directory,remote,task_id,source,*,prefix=PREFIX,
                 experiment='EXP-121-probe-allocation',module='lab.probe_allocation.coordinator'):
    if (remote.parent!=Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote.name.startswith(prefix) or '..' in remote.parts):
        raise ValueError('invalid allocation root')
    campaign = remote/'science'
    spec = SlurmJobSpec(task_id=task_id,experiment=experiment,
        submission_nonce=task_id,cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',job_name=task_id,campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out',stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'summary.json',source_sha256=source,script_sha256='0'*64,
        nodes=1,tasks=1,gpus=2,cpus=8,memory='64G',time_limit='47:55:00',
        controller_timeout_seconds=345600)
    fields = {'job-name':task_id,'account':'gehler','partition':'a100-galvani','qos':'normal',
        'comment':task_id,'nodes':1,'ntasks':1,'gpus':2,'cpus-per-task':8,'mem':'64G',
        'time':spec.time_limit,'output':spec.stdout_path,'error':spec.stderr_path,
        'chdir':campaign}
    command = ['/usr/bin/python3','-m',module,'--root',str(remote)]
    batch = ('#!/usr/bin/env bash\n'+''.join(f'#SBATCH --{key}={value}\n' for key,value in fields.items())
        +'set -euo pipefail\numask 077\nexport JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        +'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        +'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        +f'export PYTHONPATH={shlex.quote(str(remote/"repo"))}\n'
        +'exec '+shlex.join(command)+'\n').encode()
    spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(directory/'job.sbatch',batch)
    write_json_durable_no_clobber(directory/'spec.json',spec.as_dict())
    return spec

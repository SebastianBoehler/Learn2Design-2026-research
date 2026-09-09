"""One25-minute allocation; fresh five-minute smoke is the only prerequisite."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber


def prepare_plan(output, remote, name, source):
    if remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design') or not remote.name.startswith('exp100-'):
        raise ValueError('invalid deployment root')
    campaign=remote/'science'
    spec=SlurmJobSpec(task_id=name,experiment='EXP-100',submission_nonce=name,
        cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
        job_name=name,campaign_dir=campaign,stdout_path=campaign/'logs/%j.out',
        stderr_path=campaign/'logs/%j.err',result_path=campaign/'summary.json',
        source_sha256=source,script_sha256='0'*64,nodes=1,tasks=1,gpus=1,cpus=4,
        memory='16G',time_limit='00:25:00',controller_timeout_seconds=129600)
    fields={'job-name':name,'account':spec.account,'partition':spec.partition,'qos':spec.qos,
        'comment':name,'nodes':1,'ntasks':1,'gpus':1,'cpus-per-task':4,'mem':'16G','time':'00:25:00',
        'output':spec.stdout_path,'error':spec.stderr_path,'chdir':campaign}
    batch=('#!/usr/bin/env bash\n'+''.join(f'#SBATCH --{k}={v}\n' for k,v in fields.items())
        +'set -euo pipefail\numask 077\nexport PYTHONHASHSEED=0\nexport JAX_ENABLE_X64=0\n'
        +'export OPENBLAS_NUM_THREADS=4\nexport OMP_NUM_THREADS=4\nexport XLA_PYTHON_CLIENT_PREALLOCATE=false\n'
        +f'export PYTHONPATH={shlex.quote(str(remote/"repo"))}\n'
        +'exec '+shlex.join(['/usr/bin/python3','-m','lab.surrogate_followup.bootstrap',str(remote)])+'\n').encode()
    spec=replace(spec,script_sha256=hashlib.sha256(batch).hexdigest());spec.validate()
    write_bytes_durable_no_clobber(output/'job.sbatch',batch)
    write_json_durable_no_clobber(output/'spec.json',spec.as_dict())
    return spec

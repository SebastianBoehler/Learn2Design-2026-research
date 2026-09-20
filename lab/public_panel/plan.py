"""Versioned one-A100 batch plan with immutable absolute campaign deadlines."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from lab.campaigns.slurm_spec import SlurmJobSpec
from .protocol import DEADLINE, PREFIX, assignment


def prepare_plan(directory, remote, task_id, source, lane):
    assignment(lane,0)
    if (remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote.name.startswith(PREFIX) or '..' in remote.parts):
        raise ValueError('invalid public panel remote root')
    campaign = remote/lane/'science'
    spec = SlurmJobSpec(task_id=task_id,experiment='EXP-116R-public-panel-cache',
        submission_nonce=task_id,cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',job_name=task_id,campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out',stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'summary.json',source_sha256=source,script_sha256='0'*64,
        nodes=1,tasks=1,gpus=1,cpus=4,memory='32G',time_limit='07:30:00',
        controller_timeout_seconds=36000)
    fields = {'job-name':spec.job_name,'account':spec.account,'partition':spec.partition,
        'qos':spec.qos,'comment':spec.submission_nonce,'nodes':1,'ntasks':1,'gpus':1,
        'cpus-per-task':4,'mem':'32G','time':spec.time_limit,'output':spec.stdout_path,
        'error':spec.stderr_path,'chdir':spec.campaign_dir}
    clock = ('from datetime import datetime; '
        f'print(int((datetime.fromisoformat({DEADLINE!r})-datetime.now().astimezone()).total_seconds()))')
    command = ['/usr/bin/python3','-m','lab.public_panel.runner','--root',str(remote),
               '--source',source,'--lane',lane]
    batch = ('#!/usr/bin/env bash\n'+''.join(f'#SBATCH --{k}={v}\n' for k,v in fields.items())
        +'set -euo pipefail\numask 077\nexport JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        +'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        +f'export PYTHONPATH={shlex.quote(str(remote/"repo"))}\n'
        +'PUBLIC_PANEL_REMAINING=$('+shlex.join(['/usr/bin/python3','-c',clock])+')\n'
        +'test "$PUBLIC_PANEL_REMAINING" -gt 0\n'
        +'exec timeout --kill-after=10s "${PUBLIC_PANEL_REMAINING}s" '+shlex.join(command)+'\n').encode()
    spec = replace(spec,script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(directory/'job.sbatch',batch)
    write_json_durable_no_clobber(directory/'spec.json',spec.as_dict())
    return spec

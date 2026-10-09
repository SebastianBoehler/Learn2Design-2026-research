"""Exact one-GPU paired requests through the shared held-submit controller."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from .protocol import Contract, DEADLINE


def prepare_plan(output_dir, remote_root, task_id, source, topology, stage):
    rules = Contract(stage)
    rules.run_methods(topology)
    number = {'diagnostic':106, 'development':107, 'mixed-development':109, 'submission-comparison':112}[stage]
    if (remote_root.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote_root.name.startswith(f'exp{number}-') or '..' in remote_root.parts):
        raise ValueError('invalid exact reset-age deployment root')
    campaign = remote_root/'science'
    cap = '03:30:00' if stage=='diagnostic' else '08:45:00'
    spec = SlurmJobSpec(task_id=task_id, experiment=f'EXP-{number}-reset-age-{stage}',
        submission_nonce=task_id, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=task_id, campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out', stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'summary.json', source_sha256=source, script_sha256='0'*64,
        nodes=1, tasks=1, gpus=1, cpus=4, memory='32G', time_limit=cap,
        controller_timeout_seconds=43200)
    command = ['/usr/bin/python3','-m','lab.public_reference.runner','--venv',str(remote_root/'venv'),
               '--source',source,'--output',str(spec.result_path),'--topology',str(topology),
               '--age-stage',stage]
    return retain_plan(output_dir,spec,render_batch(spec,command,remote_root/'repo'))


def render_batch(spec, command, remote_repo, environment=()):
    fields = {'job-name':spec.job_name, 'account':spec.account, 'partition':spec.partition,
              'qos':spec.qos, 'comment':spec.submission_nonce, 'nodes':spec.nodes,
              'ntasks':spec.tasks, 'gpus':spec.gpus, 'cpus-per-task':spec.cpus,
              'mem':spec.memory, 'time':spec.time_limit, 'output':spec.stdout_path,
              'error':spec.stderr_path, 'chdir':spec.campaign_dir}
    seconds = ('from datetime import datetime; '
               f'print(int((datetime.fromisoformat({DEADLINE!r})-datetime.now().astimezone()).total_seconds()))')
    return ('#!/usr/bin/env bash\n'+''.join(f'#SBATCH --{k}={v}\n' for k,v in fields.items())
        +'set -euo pipefail\numask 077\nexport JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        +''.join('export '+shlex.quote(value)+'\n' for value in environment)
        +f'export PYTHONPATH={shlex.quote(str(remote_repo))}\n'
        +'RESET_AGE_REMAINING=$('+shlex.join(['/usr/bin/python3','-c',seconds])+')\n'
        +'test "$RESET_AGE_REMAINING" -gt 0\n'
        +'exec timeout --kill-after=10s "${RESET_AGE_REMAINING}s" '+shlex.join(command)+'\n').encode()


def retain_plan(output_dir, spec, batch):
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output_dir/'job.sbatch',batch)
    write_json_durable_no_clobber(output_dir/'spec.json',spec.as_dict())
    return spec

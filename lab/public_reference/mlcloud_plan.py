"""Freeze one two-hour Galvani allocation for the paired diagnostic."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from . import protocol


def prepare_plan(output_dir, remote_root, task_id, source, topology, method=None):
    if method is not None and method not in protocol.allowed_methods(topology):
        raise ValueError("unregistered method")
    arm_count = 1 if method is not None else len(protocol.ORDERS[topology])
    time_limit = f"{4 * arm_count + 1:02d}:00:00"
    if (remote_root.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote_root.name.startswith('exp092-') or '..' in remote_root.parts):
        raise ValueError('invalid exact deployment root')
    campaign = remote_root / 'science'
    spec = SlurmJobSpec(task_id=task_id, experiment=protocol.EXPERIMENT,
        submission_nonce=task_id, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=task_id, campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out', stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'summary.json', source_sha256=source, script_sha256='0'*64,
        nodes=1, tasks=1, gpus=1, cpus=4, memory='32G', time_limit=time_limit,
        controller_timeout_seconds=93600)
    fields = {'job-name': task_id, 'account': spec.account, 'partition': spec.partition,
              'qos': spec.qos, 'comment': task_id, 'nodes': 1, 'ntasks': 1, 'gpus': 1,
              'cpus-per-task': 4, 'mem': '32G', 'time': time_limit,
              'output': spec.stdout_path, 'error': spec.stderr_path, 'chdir': campaign}
    command = ['/usr/bin/python3', '-m', 'lab.public_reference.runner',
               '--venv', str(remote_root/'venv'), '--source', source,
               '--output', str(spec.result_path), '--topology', str(topology)]
    if method is not None:
        command += ['--method', method]
    batch = ('#!/usr/bin/env bash\n' + ''.join(f'#SBATCH --{k}={v}\n' for k,v in fields.items())
             + 'set -euo pipefail\numask 077\nexport JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
             + f'export PYTHONPATH={shlex.quote(str(remote_root/"repo"))}\n'
             + 'exec ' + shlex.join(command) + '\n').encode()
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output_dir/'job.sbatch', batch)
    write_json_durable_no_clobber(output_dir/'spec.json', spec.as_dict())
    return spec

"""EXP103: one bounded diagnostic allocation behind its own fresh smoke."""
from dataclasses import replace
import hashlib
from pathlib import Path
import shlex

from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.durable_artifacts import (
    write_bytes_durable_no_clobber, write_json_durable_no_clobber,
)


def latest_start_guard():
    cutoff = ('from datetime import datetime,timezone; '
              'assert datetime.now(timezone.utc) <= '
              'datetime(2026,9,8,19,30,tzinfo=timezone.utc), '
              '"third-lane latest-start window expired"')
    return shlex.join(['/usr/bin/python3', '-c', cutoff])


def prepare_plan(output, remote, task_id, source):
    if (remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote.name.startswith('exp103-') or '..' in remote.parts):
        raise ValueError('invalid exact deployment root')
    campaign = remote / 'science'
    spec = SlurmJobSpec(
        task_id=task_id, experiment='EXP-103-donor-joint-structure',
        submission_nonce=task_id, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=task_id,
        campaign_dir=campaign, stdout_path=campaign/'logs/%j.out',
        stderr_path=campaign/'logs/%j.err', result_path=campaign/'summary.json',
        source_sha256=source, script_sha256='0'*64, nodes=1, tasks=1, gpus=1,
        cpus=4, memory='32G', time_limit='02:25:00', controller_timeout_seconds=129600,
    )
    fields = {'job-name': task_id, 'account': spec.account, 'partition': spec.partition,
              'qos': spec.qos, 'comment': task_id, 'nodes': 1, 'ntasks': 1, 'gpus': 1,
              'cpus-per-task': 4, 'mem': '32G', 'time': spec.time_limit,
              'output': spec.stdout_path, 'error': spec.stderr_path, 'chdir': campaign}
    # A delayed allocation must not extend the temporary third lane past midnight.
    command = ['/usr/bin/python3', '-m', 'lab.donor_structure.runner',
               '--venv', str(remote/'venv'), '--source', source,
               '--output', str(spec.result_path)]
    batch = ('#!/usr/bin/env bash\n'
             + ''.join(f'#SBATCH --{key}={value}\n' for key, value in fields.items())
             + 'set -euo pipefail\numask 077\n'
             + 'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
             + f'export PYTHONPATH={shlex.quote(str(remote/"repo"))}\n'
             + latest_start_guard() + '\n'
             + 'exec ' + shlex.join(command) + '\n').encode()
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output/'job.sbatch', batch)
    write_json_durable_no_clobber(output/'spec.json', spec.as_dict())
    return spec

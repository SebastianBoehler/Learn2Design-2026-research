"""Versioned one-GPU scripts for one pilot and nine full arms."""
from dataclasses import replace
import hashlib
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.slurm_spec import SlurmJobSpec
from .protocol import EXPERIMENT, assignment


def smoke_plan(local, **kwargs):
    spec = prepare_smoke_plan(local, **kwargs)
    batch = (local/'job.sbatch').read_bytes().replace(b'set -euo pipefail',
        b'#SBATCH --kill-on-invalid-dep=yes\n#SBATCH --no-requeue\nset -euo pipefail', 1)
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest(),
                   controller_timeout_seconds=86400)
    spec.validate()
    (local/'job.sbatch').write_bytes(batch)
    save(local/'spec.json', spec.as_dict())
    return spec


def prepare(local, remote, name, source, python, index, pilot=False):
    assignment(index, pilot=pilot)
    key = ('pilot' if pilot else 'arm')+f'-{index}'
    campaign = remote/key
    spec = SlurmJobSpec(task_id=name,
        experiment=EXPERIMENT+('-PILOT' if pilot else ''),
        submission_nonce=name, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=name,
        campaign_dir=campaign, stdout_path=campaign/'logs/%j.out',
        stderr_path=campaign/'logs/%j.err', result_path=campaign/'result.json',
        source_sha256=source, script_sha256='0'*64, nodes=1, tasks=1,
        gpus=1, cpus=4, memory='32G',
        time_limit='01:05:00' if pilot else '04:35:00',
        controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=python,
                                remote_root=remote/'repo').decode()
    command = [python, '-m', 'lab.followup_wave.coordinator', '--root', str(remote),
               '--index', str(index)]
    if pilot:
        command.append('--pilot')
    batch = batch[:batch.rfind('exec ')] + (
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign/"mpl-cache"))}\n'
        'exec '+shlex.join(command)+'\n')
    batch = batch.replace('set -euo pipefail',
        '#SBATCH --kill-on-invalid-dep=yes\n#SBATCH --no-requeue\nset -euo pipefail', 1).encode()
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    local.mkdir(parents=True, exist_ok=False, mode=0o700)
    (local/'job.sbatch').write_bytes(batch)
    frozen(local/'spec.json', spec.as_dict())
    return spec

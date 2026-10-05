"""Bounded mechanics and full allocations using the durable Slurm controller."""
from dataclasses import replace
import hashlib
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.followup_wave.dependency import verify as verify_dependency
from lab.fresh_panel.plan import smoke_plan as base_smoke_plan
from lab.campaigns.durable_json import write_json_durable as save
from .protocol import EXPERIMENT, assignment


def smoke_plan(local, **kwargs):
    spec = base_smoke_plan(local, **kwargs)
    batch = (local/'job.sbatch').read_bytes().replace(b'set -euo pipefail',
        b'#SBATCH --exclude=galvani-cn205\nset -euo pipefail', 1)
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    (local/'job.sbatch').write_bytes(batch)
    save(local/'spec.json', spec.as_dict())
    return spec


def prepare(local, remote, name, source, python, index, mechanics=False):
    assignment(index, mechanics=mechanics)
    key = f'{"mechanics" if mechanics else "arm"}-{index}'
    campaign = remote / key
    spec = SlurmJobSpec(task_id=name, experiment=EXPERIMENT,
        submission_nonce=name, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=name,
        campaign_dir=campaign, stdout_path=campaign / 'logs/%j.out',
        stderr_path=campaign / 'logs/%j.err', result_path=campaign / 'result.json',
        source_sha256=source, script_sha256='0' * 64, nodes=1, tasks=1,
        gpus=1, cpus=4, memory='32G',
        time_limit='00:25:00' if mechanics else '04:35:00',
        controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=python, remote_root=remote / 'repo').decode()
    command = [python, '-m', 'lab.night_refine.coordinator', '--root', str(remote), '--index', str(index)]
    if mechanics:
        command.append('--mechanics')
    batch = batch[:batch.rfind('exec ')] + (
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign / "mpl-cache"))}\n'
        'exec ' + shlex.join(command) + '\n')
    batch = batch.replace('set -euo pipefail',
        '#SBATCH --exclude=galvani-cn205\n#SBATCH --kill-on-invalid-dep=yes\n#SBATCH --no-requeue\nset -euo pipefail', 1).encode()
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    local.mkdir(parents=True, exist_ok=False, mode=0o700)
    (local / 'job.sbatch').write_bytes(batch)
    frozen(local / 'spec.json', spec.as_dict())
    return spec


def validate_plan(target, spec, source, predecessors, stage):
    spec.validate()
    if (spec.cluster, spec.user, spec.account, spec.partition, spec.qos,
            spec.nodes, spec.tasks, spec.gpus) != (
            'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal', 1, 1, 1):
        raise ValueError('prepared Overnight identity differs')
    expected = {'smoke': ('00:05:00', 2, '8G'),
                'mechanics': ('00:25:00', 4, '32G'),
                'arm': ('04:35:00', 4, '32G')}[stage]
    if ((spec.time_limit, spec.cpus, spec.memory) != expected or
            spec.controller_timeout_seconds != 86400):
        raise ValueError('prepared Overnight resources differ')
    batch = (target / 'job.sbatch').read_bytes()
    if (spec.source_sha256 != source or
            hashlib.sha256(batch).hexdigest() != spec.script_sha256 or
            b'#SBATCH --exclude=galvani-cn205' not in batch or
            b'#SBATCH --no-requeue' not in batch or
            b'#SBATCH --kill-on-invalid-dep=yes' not in batch):
        raise ValueError('prepared source or script differs')
    verify_dependency(target, spec, predecessors)

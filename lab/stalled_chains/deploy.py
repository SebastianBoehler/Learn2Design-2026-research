"""One bounded stalled-slot pilot through the existing held Slurm controller."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tarfile

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.reset_age.transport import ssh, send, dispatch, dependent_plan

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / 'run_data/stalled-chains'
TESTS = ('stalled_chains', 'stalled_overnight', 'night_queue', 'slurm_duration', 'slurm_control_store', 'slurm_spec', 'slurm_controller',
         'slurm_controller_readback', 'slurm_controller_hardening', 'slurm_cli',
         'slurm_scheduler', 'mlcloud_remote_tasks', 'mlcloud_smoke',
         'resilient_remote_tasks', 'resilient_remote_tasks_unknown_failure')


def prepare(run=RUN):
    if (run / 'deployment.json').exists():
        raise FileExistsError('deployment already reserved; reconcile it, never redispatch')
    paths = {ROOT / 'lab/__init__.py', ROOT / 'lab/public_reference/assets.json',
             ROOT / 'run_data/exp092/reference/rank4_compatible.py', ROOT / 'lab/parallel_context.py',
             ROOT / 'lab/correlated_proposals/runtime.json'}
    for directory in ('lab/stalled_chains', 'lab/probe_allocation', 'lab/campaigns', 'lab/reset_age',
                      'lab/public_panel', 'lab/public_reference'):
        paths.update((ROOT / directory).glob('*.py'))
    paths.update((ROOT / 'lab/stalled_chains').glob('*.md'))
    paths.update(ROOT / f'lab/tests/test_{name}.py' for name in TESTS)
    manifest = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}
    expected = json.loads((ROOT / 'lab/public_reference/assets.json').read_text())['rank4_compatible.py']
    if manifest['run_data/exp092/reference/rank4_compatible.py'] != expected:
        raise ValueError('native asset drift')
    source = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    local = run / ('prepared-' + source[:12])
    local.mkdir(parents=True, mode=0o700)
    frozen(local / 'manifest.json', manifest)
    with tarfile.open(local / 'source.tar.gz', 'x:gz') as archive:
        for path in sorted(paths):
            blob = path.read_bytes()
            info = tarfile.TarInfo(str(path.relative_to(ROOT)))
            info.size, info.mode = len(blob), 0o600
            archive.addfile(info, BytesIO(blob))
    tests = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *[f'lab/tests/test_{name}.py' for name in TESTS]], cwd=ROOT, capture_output=True, text=True)
    frozen(local / 'tests.json', dict(exit_code=tests.returncode, stdout=tests.stdout, stderr=tests.stderr))
    if tests.returncode:
        raise ValueError('local pilot/control tests failed')
    if any(hashlib.sha256((ROOT/n).read_bytes()).hexdigest() != h for n,h in manifest.items()):
        raise ValueError('source changed during tests')
    return local, source


def science_plan(local, remote, name, source, python, *, overnight=False):
    campaign = remote / 'science'
    spec = SlurmJobSpec(task_id=name, experiment='STALLED-CHAINS-002' if overnight else 'STALLED-CHAINS-001', submission_nonce=name,
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        job_name=name, campaign_dir=campaign, stdout_path=campaign / 'logs/%j.out',
        stderr_path=campaign / 'logs/%j.err', result_path=campaign / 'result.json',
        source_sha256=source, script_sha256='0'*64, nodes=1, tasks=1, gpus=1, cpus=4,
        memory='32G', time_limit='08:30:00' if overnight else '03:55:00', controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=python, remote_root=remote / 'repo').decode()
    module = 'lab.stalled_chains.overnight' if overnight else 'lab.stalled_chains.coordinator'
    command = shlex.join([python, '-m', module, '--root', str(remote)])
    batch = batch[:batch.rfind('exec ')] + (
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        'export MPLCONFIGDIR="' + str(campaign / 'mpl-cache') + '"\nexec ' + command + '\n')
    if overnight:
        batch = batch.replace('set -euo pipefail',
            '#SBATCH --deadline=2026-09-21T03:00:00\n'
            '#SBATCH --kill-on-invalid-dep=yes\nset -euo pipefail', 1)
    blob = batch.encode()
    spec = replace(spec, script_sha256=hashlib.sha256(blob).hexdigest())
    spec.validate()
    local.mkdir(parents=True, mode=0o700)
    (local / 'job.sbatch').write_bytes(blob)
    frozen(local / 'spec.json', spec.as_dict())
    return spec


def launch():
    local, source = prepare()
    # No JAX, builds or evaluator calls on the login node.
    from lab.public_panel.deploy import preflight
    preflight(local)
    runtime = json.loads((ROOT / 'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json; print(json.dumps({n:m.version(n) for n in '
            + repr(list(runtime['versions'])) + '},sort_keys=True))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != runtime['versions']:
        raise ValueError('pinned runtime versions drifted')
    frozen(local / 'runtime-versions.json', versions)
    name = 'stalled-chains-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design') / name
    row = dict(name=name, source=source, local_root=str(local), remote_root=str(remote), jobs={})
    frozen(RUN / 'deployment.json', row)
    ssh('set -euo pipefail; umask 077; mkdir ' + shlex.quote(str(remote)) + '; mkdir -p ' +
        shlex.join([str(remote / p) for p in ('repo', 'smoke/control', 'smoke/logs',
                                            'science/control', 'science/logs')]))
    for file in ('source.tar.gz', 'manifest.json'):
        send(local / file, remote / file)
    code = ('import tarfile,json,hashlib; from pathlib import Path; r=Path(' + repr(str(remote)) + '); '
        'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data"); '
        'm=json.loads((r/"manifest.json").read_text()); '
        'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3', '-c', code]))
    gate = prepare_smoke_plan(local / 'smoke/control', task_id=name + '-gate',
        submission_nonce=name + '-gate', cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', remote_campaign=remote / 'smoke',
        remote_root=remote / 'repo', remote_python='/usr/bin/python3', source_sha256=source)
    identity = dispatch(local / 'smoke', remote, gate)
    row['jobs']['infrastructure'] = identity['job_id']
    frozen(local / 'gate-dispatched.json', row)
    spec = science_plan(local / 'science/control', remote, name + '-science', source, python)
    dependency = {k: identity[k] for k in ('job_id', 'cluster', 'user', 'account', 'job_name')}
    dependency['kind'] = 'afterok'
    identity = dispatch(local / 'science', remote,
                        dependent_plan(local / 'science/control', spec, dependency))
    row['jobs']['science'] = identity['job_id']
    frozen(local / 'dispatched.json', row)
    print(json.dumps(row, indent=2), flush=True)


if __name__ == '__main__':
    launch()

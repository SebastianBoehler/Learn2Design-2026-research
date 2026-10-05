"""Bound one future authorized allocation to frozen bytes and an exiting worker."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_source(root):
    manifest = json.loads((root / 'source-manifest.json').read_text())
    identity = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    if identity != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    for name, expected in manifest['files'].items():
        path = root / name
        if not path.resolve().is_relative_to(root.resolve()) or digest(path) != expected:
            raise ValueError(f'executed source differs: {name}')
    return identity


def bounded(command, seconds):
    """Interrupt this worker's process group, then kill it; never retry a run."""
    environment = dict(os.environ, LEARN2DESIGN_WORKER_DEADLINE=str(time.time() + seconds))
    process = subprocess.Popen(command, start_new_session=True, env=environment)
    try:
        return process.wait(timeout=max(.01, seconds)), False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGINT)
        except ProcessLookupError:
            pass
        try:
            return process.wait(timeout=30), True
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            return process.wait(timeout=10), True


def execute(root, key, assignment_sha256):
    started = time.monotonic()
    directory = root / key
    outcome = {'status': 'failed', 'job_id': os.environ.get('SLURM_JOB_ID')}
    try:
        source = verify_source(root)
        outcome['source_sha256'] = source
        assignment_path = directory / 'assignment.json'
        if digest(assignment_path) != assignment_sha256:
            raise ValueError('assignment bytes differ from versioned script')
        case = json.loads(assignment_path.read_text())
        identity = json.loads((directory / 'identity.json').read_text())
        expected = dict(source_sha256=source, job_id=os.environ['SLURM_JOB_ID'],
                        cluster='galvani', user='gfh527', account='gehler')
        if any(identity.get(k) != v for k, v in expected.items()):
            raise ValueError('allocation identity differs')
        # Exit the runtime probe before worker JAX initializes, releasing its GPU memory.
        probe = ('from pathlib import Path; '
                 'from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2; '
                 'from lab.campaigns.durable_artifacts import write_json_durable_no_clobber; '
                 'import sys; write_json_durable_no_clobber(Path(sys.argv[1]), '
                 'collect_runtime_provenance_v2())')
        subprocess.run([sys.executable, '-c', probe, str(directory / 'runtime.json')],
                       check=True, timeout=120)
        runtime = json.loads((directory / 'runtime.json').read_text())
        devices = runtime['jax']['devices']
        if (runtime['jax']['default_backend'] != 'gpu' or len(devices) != 1
                or devices[0]['device_kind'] != 'NVIDIA A100-PCIE-40GB'):
            raise ValueError('proposed A100 runtime differs; retain probe and stop')
        expected_packages = {'dfbench': '0.3.3', 'jax': '0.9.0.1',
                             'jaxlib': '0.9.0.1', 'differometor': '0.0.5'}
        if (not runtime['jax']['enable_x64'] or runtime['cuda']['major'] != 13
                or any(runtime['packages'][k]['version'] != v for k, v in expected_packages.items())):
            raise ValueError('proposed evaluator/CUDA/x64 compatibility differs')
        command = [sys.executable, '-m', 'lab.deadline_panel.worker',
                   '--package', str(root / 'package'), '--method', case['method'],
                   '--output', str(directory / 'run'), '--topology-seed', str(case['topology_seed']),
                   '--optimizer-seed', str(case['optimizer_seed']),
                   '--stop-seconds', str(case['stop_seconds'])]
        # Reserve 90 seconds for interrupt, kill and durable process accounting.
        seconds = case['allocation_seconds'] - 90 - (time.monotonic() - started)
        if seconds < case['stop_seconds'] + 30:
            raise RuntimeError('insufficient allocation time before scoring')
        code, timed_out = bounded(command, seconds)
        outcome.update(exit_code=code, timed_out=timed_out,
                       status='success' if code == 0 and not timed_out else 'failed')
        outcome['files'] = {str(p.relative_to(directory)): digest(p)
                            for p in (directory / 'run').glob('*') if p.is_file()}
    except BaseException:
        outcome['error'] = traceback.format_exc()
    finally:
        outcome.update(wall_seconds=time.monotonic() - started,
                       ended_at=datetime.now(timezone.utc).isoformat())
        frozen(directory / 'process.json', outcome)
    if outcome['status'] != 'success':
        raise SystemExit(1)
    return outcome


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--key', required=True)
    parser.add_argument('--assignment-sha256', required=True)
    execute(**vars(parser.parse_args()))

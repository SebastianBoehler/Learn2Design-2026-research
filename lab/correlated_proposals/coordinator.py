"""Finite allocation controller with local gates and no network admission."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
import traceback
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.probe_allocation.coordinator import stage, read_rows
from lab.probe_allocation.identity import verify, package
from .protocol import LIMIT, assignments, required_seconds
from . import gates


def run(root):
    source = verify(root)
    identity = json.loads((root / 'science/identity.json').read_text())
    if identity['job_id'] != os.environ.get('SLURM_JOB_ID') or identity['source_sha256'] != source:
        raise ValueError('allocation identity mismatch')
    gpus = os.environ.get('CUDA_VISIBLE_DEVICES', '').split(',')
    if len(gpus) != 2 or len(set(gpus)) != 2 or not all(gpus):
        raise ValueError('two distinct allocated GPUs required')
    started = time.monotonic()
    frozen(root / 'started.json', dict(source=source, job_id=identity['job_id'],
        utc=datetime.now(timezone.utc).isoformat(), limit_seconds=LIMIT, gpus=gpus))
    package(root)
    runtime = json.loads((root / 'repo/lab/correlated_proposals/runtime.json').read_text())
    python = Path(runtime['python'])
    if not python.is_file():
        raise ValueError('preregistered offline environment unavailable')
    rows, stopped = {}, None
    for index in range(14):
        if LIMIT - (time.monotonic() - started) < required_seconds(index):
            stopped = 'insufficient complete-panel/block time'
            break
        frozen(root / 'assignments' / f'{index}.json', assignments(index))
        stage(root, index, gpus, python, True, 'lab.correlated_proposals.worker')
        if not (root / 'freshness.json').is_file():
            raise ValueError('freshness gate missing before scoring')
        frozen(root / 'blocks' / str(index) / 'coordinator-gpu-gate.json',
               require_gpu_free_processes((os.getpid(),)))
        stage(root, index, gpus, python, False, 'lab.correlated_proposals.worker')
        rows[index] = read_rows(root, index, source)
        review = gates.diagnostic(rows) if index == 3 else gates.development(rows) if index == 9 else {}
        if review and not review['passed']:
            stopped = 'diagnostic gate failed' if index == 3 else 'development gate failed or inconclusive'
        frozen(root / 'decisions' / f'{index}.json', dict(source=source, index=index,
            review=review, stopped=stopped, continue_campaign=stopped is None))
        if stopped:
            break
    frozen(root / 'science/summary.json', dict(status='success', source=source,
        completed_blocks=sorted(rows), stopped=stopped, review=gates.final(rows),
        promotion_authorized=False, elapsed_seconds=time.monotonic() - started,
        ended_at=datetime.now(timezone.utc).isoformat()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    root = parser.parse_args().root
    try:
        run(root)
    except BaseException:
        frozen(root / 'failure.json', dict(status='failed', error=traceback.format_exc(),
                                           utc=datetime.now(timezone.utc).isoformat()))
        raise

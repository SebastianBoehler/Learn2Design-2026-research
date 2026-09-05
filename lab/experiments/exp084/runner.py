"""Sequential fresh-process execution; no automatic retry of failed arms."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
from lab.campaigns.durable_json import write_json_durable
from lab.analysis.exp084 import validate_row, validate_campaign, validate_identity
from . import protocol
from .identity import require_source


def run(output, raw_dir, probe, source):
    require_source(source)
    if output.exists() or (raw_dir.exists() and any(raw_dir.iterdir())):
        raise ValueError('science result paths must be fresh')
    raw_dir.mkdir(parents=True, exist_ok=True)
    probe_row = json.loads(probe.read_text())
    completed, failures = [], []
    try:
        for topology, optimizer, proposal, arm in protocol.tasks():
            require_source(source)
            task = protocol.task_id(topology, optimizer, proposal, arm)
            destination = raw_dir / f'{task}.json'
            env = dict(os.environ, JAX_COMPILATION_CACHE_DIR=str(raw_dir.parent / 'cache' / task))
            process = subprocess.run([sys.executable, '-m', 'lab.experiments.exp084.worker',
                '--topology', str(topology), '--optimizer', str(optimizer), '--proposal', str(proposal),
                '--arm', arm, '--output', str(destination), '--probe', str(probe), '--source', source],
                env=env, timeout=4500, check=False)
            if not destination.exists():
                process.check_returncode()
                raise ValueError('worker produced no result')
            row = json.loads(destination.read_text())
            require_source(source)
            validate_identity(row, probe_row, source)
            if row['task_id'] != task or row['source'] != source:
                raise ValueError('worker result identity mismatch')
            try:
                process.check_returncode()
                validate_row(row, probe_row, source)
            except (ValueError, subprocess.CalledProcessError) as error:
                failure = {'task_id': task, 'file': destination.name,
                           'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
                           'error': str(error), 'status': 'failed'}
                write_json_durable(raw_dir / f'{task}.validation.json', failure)
                failures.append(failure)
                continue
            completed.append({'task_id': task, 'file': destination.name,
                              'sha256': hashlib.sha256(destination.read_bytes()).hexdigest()})
        summary = {'experiment': protocol.EXPERIMENT, 'status': 'failed' if failures else 'success', 'source': source,
                   'rows': completed, 'failures': failures, 'promotion_authorized': False}
        if not failures:
            summary['recomputed'] = validate_campaign(summary, raw_dir, probe_row, source)
    except BaseException:
        write_json_durable(output, {'experiment': protocol.EXPERIMENT, 'status': 'failed',
            'source': source, 'rows': completed, 'failures': failures, 'error': traceback.format_exc(), 'promotion_authorized': False})
        raise
    write_json_durable(output, summary)
    if failures:
        raise RuntimeError(f"{len(failures)} arms failed; independent arms completed, no promotion")
    return summary


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('output', 'raw-dir', 'probe'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--source', required=True)
    run(**vars(p.parse_args()))

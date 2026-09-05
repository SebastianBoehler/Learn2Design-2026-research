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
from lab.analysis.exp084 import validate_row, validate_campaign
from . import protocol
from .identity import require_source


def run(output, raw_dir, probe, source):
    require_source(source)
    if output.exists() or (raw_dir.exists() and any(raw_dir.iterdir())):
        raise ValueError('science result paths must be fresh')
    raw_dir.mkdir(parents=True, exist_ok=True)
    probe_row = json.loads(probe.read_text())
    completed = []
    try:
        for topology, optimizer, proposal, arm in protocol.tasks():
            task = protocol.task_id(topology, optimizer, proposal, arm)
            destination = raw_dir / f'{task}.json'
            env = dict(os.environ, JAX_COMPILATION_CACHE_DIR=str(raw_dir.parent / 'cache' / task))
            subprocess.run([sys.executable, '-m', 'lab.experiments.exp084.worker',
                '--topology', str(topology), '--optimizer', str(optimizer), '--proposal', str(proposal),
                '--arm', arm, '--output', str(destination), '--probe', str(probe), '--source', source],
                env=env, timeout=4500, check=True)
            row = json.loads(destination.read_text())
            if row['status'] != 'success' or row['task_id'] != task or row['source'] != source:
                raise ValueError('worker result identity mismatch')
            validate_row(row, probe_row, source)
            completed.append({'task_id': task, 'file': destination.name,
                              'sha256': hashlib.sha256(destination.read_bytes()).hexdigest()})
        summary = {'experiment': protocol.EXPERIMENT, 'status': 'success', 'source': source,
                   'rows': completed, 'promotion_authorized': False}
        summary['recomputed'] = validate_campaign(summary, raw_dir, probe_row, source)
    except BaseException:
        write_json_durable(output, {'experiment': protocol.EXPERIMENT, 'status': 'failed',
            'source': source, 'rows': completed, 'error': traceback.format_exc(), 'promotion_authorized': False})
        raise
    write_json_durable(output, summary)
    return summary


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('output', 'raw-dir', 'probe'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--source', required=True)
    run(**vars(p.parse_args()))

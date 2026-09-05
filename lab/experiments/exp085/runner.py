"""Probe then bounded independent workers, with durable per-row validation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import traceback
from lab.campaigns.durable_json import write_json_durable
from . import protocol
from .identity import require_source
from .worker import prepare, runtime
from .analysis import validate


def run(output, source):
    require_source(source)
    if output.exists():
        raise ValueError('existing campaign result')
    root = output.parent
    raw = root / 'raw'
    raw.mkdir(exist_ok=False)
    probe_path = root / 'runtime_probe.json'
    probe = {'source': source, 'status': 'success', 'objective_evaluations': 0,
             'runtime': runtime(), 'identities': {str(t): prepare(t)[2] for t in protocol.TOPOLOGIES}}
    write_json_durable(probe_path, probe)
    rows, failures = [], []
    try:
        for t, n in protocol.tasks():
            require_source(source)
            task = protocol.task_id(t, n)
            path = raw / (task + '.json')
            command = [sys.executable, '-m', 'lab.experiments.exp085.worker', '--topology', str(t),
                '--size', str(n), '--source', source, '--output', str(path), '--probe', str(probe_path)]
            process = subprocess.run(command, timeout=660, check=False)
            if not path.exists():
                raise RuntimeError('worker missing identity-bound result')
            row = json.loads(path.read_text())
            if row['identity'] != probe['identities'][str(t)] or row['source'] != source or row['runtime'] != probe['runtime']:
                raise ValueError('shared runtime/source/proposal drift')
            reference = {'task_id': task, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
            try:
                process.check_returncode()
                metrics = validate(row, probe, source)
                rows.append(reference | metrics)
                write_json_durable(raw / (task + '.validation.json'), reference | metrics)
            except (ValueError, subprocess.CalledProcessError) as error:
                failure = reference | {'error': str(error)}
                failures.append(failure)
                write_json_durable(raw / (task + '.validation.json'), failure)
        summary = {'status': 'failed' if failures else 'success', 'source': source,
                   'rows': rows, 'failures': failures, 'promotion_authorized': False}
    except BaseException:
        write_json_durable(output, {'status': 'failed', 'source': source, 'rows': rows,
            'failures': failures, 'error': traceback.format_exc(), 'promotion_authorized': False})
        raise
    write_json_durable(output, summary)
    if failures:
        raise RuntimeError('profile has failed rows; no selection')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    run(**vars(p.parse_args()))

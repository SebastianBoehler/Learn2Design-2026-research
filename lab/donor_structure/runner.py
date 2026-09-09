"""GPU-free setup, exiting probes, isolated paired arms and durable failures."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.public_reference.runner import PACKAGES
from . import protocol
from .analysis import paired_gate, validate, validate_artifacts
from .identity import require_source


def run(output, source, venv=None, deadline=None):
    require_source(source)
    if output.exists():
        raise ValueError('existing result')
    if deadline is None:
        deadline = time.monotonic() + protocol.RUNNER_WALL_SECONDS
    if venv is not None:
        if venv.exists():
            raise ValueError('existing runtime')
        try:
            subprocess.run([sys.executable, '-m', 'venv', str(venv)], check=True, timeout=60)
            python = str(venv/'bin/python')
            subprocess.run([python, '-m', 'pip', 'install', '--disable-pip-version-check',
                            '--no-input', '--only-binary=:all:', *PACKAGES], check=True, timeout=600)
            subprocess.run([python, '-m', __spec__.name, '--output', str(output), '--source', source,
                            '--deadline', str(deadline)], check=True,
                           timeout=max(1, deadline-time.monotonic()+30))
        except BaseException:
            if not output.exists():
                save(output, {'status': 'failed', 'source': source, 'error': traceback.format_exc()})
            raise
        return
    root = output.parent
    rows, raw_rows = [], []
    try:
        for topology in protocol.TOPOLOGIES:
            target = root / str(topology)
            target.mkdir(exist_ok=False)
            raw = target/'raw'
            raw.mkdir()
            probe_path = target/'runtime_probe.json'
            command = [sys.executable, '-m', 'lab.donor_structure.worker', '--source', source,
                       '--topology', str(topology)]
            subprocess.run(command + ['--output', str(probe_path)], check=True, timeout=300)
            probe = json.loads(probe_path.read_text())
            save(target/'probe_process_gate.json',
                 require_gpu_free_processes((os.getpid(), probe['probe_pid'])))
            for method in protocol.ORDERS[topology]:
                require_source(source)
                if deadline-time.monotonic() < protocol.ARM_WALL_SECONDS:
                    raise RuntimeError('insufficient remaining allocation for a complete prefix')
                path = raw/f'{method}-result.json'
                process = subprocess.run(command + ['--output', str(path), '--method', method,
                    '--probe', str(probe_path)], check=False, timeout=protocol.ARM_WALL_SECONDS)
                row = json.loads(path.read_text())
                process.check_returncode()
                result = validate(row, probe, source)
                artifact_result = validate_artifacts(row, raw/row['artifact_directory'])
                save(raw/f'{method}-validation.json', result)
                save(raw/f'{method}-artifact-validation.json', artifact_result)
                rows.append(result)
                raw_rows.append(row)
        gate = paired_gate(rows, raw_rows)
        save(output, {'status': 'success', 'source': source, 'rows': rows,
                      'gate': gate, 'promotion_authorized': False})
    except BaseException:
        save(output, {'status': 'failed', 'source': source, 'rows': rows,
                      'error': traceback.format_exc(), 'promotion_authorized': False})
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--venv', type=Path)
    parser.add_argument('--deadline', type=float)
    run(**vars(parser.parse_args()))

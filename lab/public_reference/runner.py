"""GPU-free bootstrap, exiting probe and one independently persisted comparison."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from . import protocol
from .analysis import validate
from .identity import require_source

PACKAGES = ('jax[cuda13]==0.9.0.1', 'dfbench[cuda13]==0.3.3', 'differometor==0.0.5',
            'optax==0.2.8', 'numpy==2.4.6', 'h5py==3.16.0')


def run(output, source, topology, venv=None, method=None):
    methods = protocol.ORDERS[topology] if method is None else (method,)
    if any(m not in protocol.allowed_methods(topology) for m in methods):
        raise ValueError("unregistered method")
    require_source(source)
    if output.exists():
        raise ValueError('existing result')
    if venv is not None:
        if venv.exists():
            raise ValueError('existing runtime')
        try:
            subprocess.run([sys.executable, '-m', 'venv', str(venv)], check=True, timeout=60)
            python = str(venv / 'bin/python')
            subprocess.run([python, '-m', 'pip', 'install', '--disable-pip-version-check',
                            '--no-input', '--only-binary=:all:', *PACKAGES], check=True, timeout=600)
            subprocess.run([python, '-m', __spec__.name, '--output', str(output),
                            '--source', source, '--topology', str(topology)]
                           + ([] if method is None else ['--method', method]), check=True)
        except BaseException:
            if not output.exists():
                save(output, {'status': 'failed', 'source': source, 'error': traceback.format_exc()})
            raise
        return
    root = output.parent
    raw = root / 'raw'
    raw.mkdir(exist_ok=False)
    probe_path = root / 'runtime_probe.json'
    command = [sys.executable, '-m', 'lab.public_reference.worker', '--source', source, '--topology', str(topology)]
    subprocess.run(command + ['--output', str(probe_path)], check=True, timeout=300)
    probe = json.loads(probe_path.read_text())
    save(root / 'probe_process_gate.json', require_gpu_free_processes((os.getpid(), probe['probe_pid'])))
    rows, failures = [], []
    try:
        for method in methods:
            require_source(source)
            path = raw / f'{method}-result.json'
            process = subprocess.run(command + ['--output', str(path), '--method', method,
                                     '--probe', str(probe_path)], timeout=16200, check=False)
            row = json.loads(path.read_text())
            if row['source'] != source or row['runtime'] != probe['runtime'] or row['identity'] != probe['identity']:
                raise ValueError('shared identity drift')
            try:
                process.check_returncode()
                result = validate(row, probe, source)
                rows.append(result)
                save(raw / f'{method}-validation.json', result)
            except (ValueError, subprocess.CalledProcessError) as error:
                failures.append({'method': method, 'error': str(error)})
                save(raw / f'{method}-validation.json', failures[-1])
                break
        save(output, {'status': 'failed' if failures else 'success', 'source': source,
                      'rows': rows, 'failures': failures, 'promotion_authorized': False})
    except BaseException:
        save(output, {'status': 'failed', 'source': source, 'rows': rows,
                      'failures': failures, 'error': traceback.format_exc()})
        raise
    if failures:
        raise RuntimeError('incomplete paired diagnostic')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    p.add_argument('--topology', type=int, choices=protocol.TOPOLOGIES, required=True)
    p.add_argument('--venv', type=Path)
    p.add_argument('--method', choices=protocol.METHODS)
    run(**vars(p.parse_args()))

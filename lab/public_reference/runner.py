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
from .identity import HERE, require_source

PACKAGES = ('jax[cuda13]==0.9.0.1', 'dfbench[cuda13]==0.3.3', 'differometor==0.0.5',
            'optax==0.2.8', 'numpy==2.4.6', 'h5py==3.16.0')


def run(output, source, topology, venv=None, method=None, selection_repeat=False,
        geometry_repeat=False, fresh_geometry_repeat=False, age_stage=None):
    from lab.reset_age.protocol import contract
    rules = contract(age_stage)
    methods = rules.run_methods(topology, method, selection_repeat, geometry_repeat,
                                   fresh_geometry_repeat)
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
                           + ([] if method is None else ['--method', method])
                           + (['--selection-repeat'] if selection_repeat else [])
                           + (['--geometry-repeat'] if geometry_repeat else [])
                           + (['--fresh-geometry-repeat'] if fresh_geometry_repeat else [])
                           + (['--age-stage', age_stage] if age_stage else []), check=True)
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
    if age_stage:
        command += ['--age-stage', age_stage]
    subprocess.run(command + ['--output', str(probe_path)], check=True, timeout=300)
    probe = json.loads(probe_path.read_text())
    save(root / 'probe_process_gate.json', require_gpu_free_processes((os.getpid(), probe['probe_pid'])))
    rows, failures, raw_rows = [], [], {}
    try:
        for arm_index, method in enumerate(methods):
            require_source(source)
            path = raw / f'{method}-result.json'
            extra, timeout = [], 16200
            if age_stage:
                from lab.reset_age.deadline import process_timeout
                extra = ['--age-arm-index', str(arm_index)]
                timeout = process_timeout(7200 if age_stage=='diagnostic' else 16200)
            process = subprocess.run(command + ['--output', str(path), '--method', method,
                                     '--probe', str(probe_path)] + extra, timeout=timeout, check=False)
            row = json.loads(path.read_text())
            if row['source'] != source or row['runtime'] != probe['runtime'] or row['identity'] != probe['identity']:
                raise ValueError('shared identity drift')
            try:
                process.check_returncode()
                if method in ('rank4', 'rank4_logit_diversity', 'rank4_reset_age', 'rank4_mixed_age'):
                    from .screen_audit import verify
                    if age_stage:
                        from lab.reset_age.observations import verify_screen as verify
                    original = json.loads((HERE/'assets.json').read_text())['rank4_compatible.py']
                    if verify(row, path, original) != row.get('screen_audit', {}).get('validation'):
                        raise ValueError('screen audit validation drift')
                if age_stage == 'submission-comparison' and method == 'rank4_mixed_age':
                    from lab.reset_age.submission_package import verify_run_package
                    if verify_run_package(row, path) != row['submission_package']['validation']:
                        raise ValueError('packaged candidate validation drift')
                result = (validate(row, probe, source, age_stage=age_stage) if age_stage
                          else validate(row, probe, source))
                rows.append(result)
                raw_rows[method] = row
                save(raw / f'{method}-validation.json', result)
            except (ValueError, subprocess.CalledProcessError) as error:
                failures.append({'method': method, 'error': str(error)})
                save(raw / f'{method}-validation.json', failures[-1])
                break
        paired_screen = None
        if (geometry_repeat or fresh_geometry_repeat or age_stage) and not failures and len(methods)==2:
            from .screen_audit import compare_pair
            if age_stage:
                from lab.reset_age.observations import compare_pair
            if age_stage == 'submission-comparison':
                from lab.reset_age.submission_validation import compare_pair
            paired_screen = compare_pair(raw_rows)
        save(output, {'status': 'failed' if failures else 'success', 'source': source,
                      'rows': rows, 'failures': failures, 'paired_screen': paired_screen,
                      'promotion_authorized': False})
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
    p.add_argument('--topology', type=int, required=True)
    p.add_argument('--venv', type=Path)
    p.add_argument('--method')
    p.add_argument('--selection-repeat', action='store_true')
    p.add_argument('--geometry-repeat', action='store_true')
    p.add_argument('--fresh-geometry-repeat', action='store_true')
    from lab.reset_age.protocol import STAGES
    p.add_argument('--age-stage', choices=STAGES)
    run(**vars(p.parse_args()))

"""Future GPU-free six-worker sequence; no submission or automatic retry."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback
from lab.analysis.parallel_depth import readouts
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.parallel_identity import require_source, CONTROL_SHA256

MATRIX = ((360, 'control'), (360, 'parallel4'), (360, 'parallel8'),
          (361, 'parallel8'), (361, 'parallel4'), (361, 'control'))


def validate(row, probe, source, topology, arm):
    if (row['source'] != source or row['identity'] != probe['identities'][str(topology)]
            or row['runtime'] != probe['runtime'] or row['topology'] != topology or row['arm'] != arm
            or row['parent_gate']['gpu_context_absent'] is not True):
        raise ValueError('shared worker identity mismatch')
    if row['status'] != 'success' or row['budget_seconds'] != 14400:
        raise ValueError('failed or wrong-budget worker')
    expected_size = {'control': 1, 'parallel4': 4, 'parallel8': 8}[arm]
    if row['size'] != expected_size:
        raise ValueError('wrong worker size')
    if row['initial_sha256'] != probe['identities'][str(topology)]['arm_initial_sha256'][arm]:
        raise ValueError('initial parameter mismatch')
    if arm == 'control' and row.get('control_sha256') != CONTROL_SHA256:
        raise ValueError('submitted control mismatch')
    points = readouts(row['trace'], expected_size, row['eval_count'], row['scored_seconds'])
    if points != row['readouts'] or points[-1]['chain_best'] != row['chain_best']:
        raise ValueError('readout mismatch')
    return {'topology': topology, 'arm': arm, 'readouts': points}


def run(output, source, control_path):
    require_source(source)
    if hashlib.sha256(control_path.read_bytes()).hexdigest() != CONTROL_SHA256:
        raise ValueError('submitted control mismatch')
    if output.exists():
        raise ValueError('existing full comparison')
    root = output.parent
    raw = root/'raw'
    raw.mkdir(exist_ok=False)
    probe_path = root/'runtime_probe.json'
    command = [sys.executable, '-m', 'lab.parallel_worker', '--source', source]
    subprocess.run(command + ['--output', str(probe_path)], check=True, timeout=300)
    probe = json.loads(probe_path.read_text())
    save(root/'probe_process_gate.json', require_gpu_free_processes((os.getpid(), probe['probe_pid'])))
    rows, failures = [], []
    try:
        for t, arm in MATRIX:
            path = raw/f'{t}-{arm}.json'
            process = subprocess.run(command + ['--output', str(path), '--topology', str(t),
                '--arm', arm, '--probe', str(probe_path), '--control-path', str(control_path)],
                check=False, timeout=15600)
            row = json.loads(path.read_text())
            if row['source'] != source or row['runtime'] != probe['runtime'] or row['identity'] != probe['identities'][str(t)]:
                raise ValueError('shared source/runtime/proposal mismatch')
            receipt = {'topology':t,'arm':arm,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
            try:
                process.check_returncode()
                result = validate(row, probe, source, t, arm)
                rows.append(receipt | result)
                save(path.with_suffix('.validation.json'), rows[-1])
            except (ValueError, subprocess.CalledProcessError) as error:
                failures.append(receipt | {'error':str(error)})
                save(path.with_suffix('.validation.json'), failures[-1])
        save(output, {'status':'failed' if failures else 'success','source':source,
                      'rows':rows,'failures':failures,'promotion_authorized':False})
    except BaseException:
        save(output, {'status':'failed','source':source,'rows':rows,'failures':failures,
                      'error':traceback.format_exc(),'promotion_authorized':False})
        raise
    if failures:
        raise RuntimeError('incomplete full comparison')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--source',required=True)
    p.add_argument('--control-path',type=Path,required=True)
    run(**vars(p.parse_args()))

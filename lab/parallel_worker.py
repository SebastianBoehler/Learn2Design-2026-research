"""Future four-hour comparison worker and exiting zero-evaluation probe."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
import traceback
from lab.parallel_context import prepare
from lab.parallel_control import optimize as control
from lab.parallel_optimizer import optimize as parallel
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance
from lab.analysis.parallel_depth import readouts

ROOT = Path(__file__).resolve().parents[1]
TOPOLOGIES = (360, 361)
SECONDS = 14400
ARMS = {'control': 1, 'parallel4': 4, 'parallel8': 8}


def source_paths():
    return ([ROOT/'lab'/name for name in ('parallel_worker.py', 'parallel_context.py',
            'parallel_control.py', 'parallel_optimizer.py', 'scalar_trace.py', 'parallel_run.py')]
            + [ROOT/'lab/analysis/parallel_depth.py']
            + sorted((ROOT/'lab/campaigns').glob('*.py')))


def fingerprint():
    h = hashlib.sha256()
    for p in source_paths():
        h.update(p.relative_to(ROOT).as_posix().encode() + b'\0' + p.read_bytes() + b'\0')
    return h.hexdigest()


def context(t):
    i = TOPOLOGIES.index(t)
    obj, population, identity = prepare(t, 86101+i, 86201+i, SECONDS)
    identity['arm_initial_sha256'] = {
        arm: hashlib.sha256(population[:n].tobytes()).hexdigest() for arm,n in ARMS.items()}
    return obj, population, identity


def runtime():
    r = collect_runtime_provenance()
    validate_runtime_provenance(r, expected_evaluator=
        '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68')
    j = r['jax']
    if not (j['enable_x64'] and j['default_backend'] == 'gpu' and len(j['devices']) == 1
            and j['devices'][0]['device_kind'] == 'NVIDIA A100-PCIE-40GB'):
        raise ValueError('four-hour runtime mismatch')
    return r


def run(output, source, topology=None, arm=None, probe=None, control_path=None):
    if source != fingerprint() or output.exists():
        raise ValueError('source drift or existing output')
    if topology is None:
        save(output, {'source': source, 'runtime': runtime(), 'probe_pid': os.getpid(),
                      'objective_evaluations': 0,
                      'identities': {str(t): context(t)[2] for t in TOPOLOGIES}})
        return
    if arm not in ARMS or probe is None or (arm == 'control' and control_path is None):
        raise ValueError('missing worker contract')
    expected = json.loads(probe.read_text())
    gate = require_gpu_free_processes((os.getppid(), expected['probe_pid']))
    r = runtime()
    obj, population, identity = context(topology)
    if expected['source'] != source or expected['runtime'] != r or expected['identities'][str(topology)] != identity:
        raise ValueError('runtime/proposal probe mismatch')
    row = {'source': source, 'runtime': r, 'identity': identity, 'parent_gate': gate,
           'topology': topology, 'arm': arm, 'size': ARMS[arm], 'budget_seconds': SECONDS,
           'initial_sha256': identity['arm_initial_sha256'][arm]}
    save(output.with_suffix('.probe.json'), row)
    started = time.monotonic()

    def persist(state):
        save(output.with_suffix('.progress.json'), row | state)

    try:
        if arm == 'control':
            result = control(obj, population[0], identity['optimizer_seed'], control_path, persist)
        else:
            result = parallel(obj, population[:ARMS[arm]], persist)
        row.update(result)
        if row['initial_sha256'] != identity['arm_initial_sha256'][arm]:
            raise ValueError('initial parameter mismatch')
        row['readouts'] = readouts(row['trace'], ARMS[arm], row['eval_count'], row['scored_seconds'])
        if row['readouts'][-1]['chain_best'] != row['chain_best']:
            raise ValueError('final incumbent mismatch')
        row['status'] = 'success'
    except Exception:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        row['worker_seconds'] = time.monotonic() - started
        save(output, row)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    p.add_argument('--topology', type=int, choices=TOPOLOGIES)
    p.add_argument('--arm', choices=tuple(ARMS))
    p.add_argument('--probe', type=Path)
    p.add_argument('--control-path', type=Path)
    run(**vars(p.parse_args()))

"""Isolated probe or one topology's shared prefix and matched tails."""
import argparse
import json
import os
from pathlib import Path
import time
import traceback
from lab.parallel_context import prepare
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance
from . import protocol
from .identity import require_source
from .optimizer import optimize, branches


def runtime():
    r = collect_runtime_provenance()
    validate_runtime_provenance(r, expected_evaluator=protocol.EVALUATOR)
    j = r['jax']
    if not (j['enable_x64'] and j['default_backend'] == 'gpu' and len(j['devices']) == 1
            and j['devices'][0]['device_kind'] == protocol.GPU):
        raise ValueError('runtime mismatch')
    return r


def context(t, seconds):
    opt, proposal, _ = protocol.seeds(t)
    return prepare(t, opt, proposal, seconds)


def run(output, source, topology=None, probe=None):
    require_source(source)
    if output.exists():
        raise ValueError('existing result')
    if topology is None:
        save(output, {'source': source, 'runtime': runtime(), 'probe_pid': os.getpid(),
                      'objective_evaluations': 0,
                      'identities': {str(t): context(t, protocol.PREFIX_SECONDS)[2] for t in protocol.TOPOLOGIES}})
        return
    expected = json.loads(probe.read_text())
    gate = require_gpu_free_processes((os.getppid(), expected['probe_pid']))
    r = runtime()
    obj, population, identity = context(topology, protocol.PREFIX_SECONDS)
    if expected['source'] != source or expected['identities'][str(topology)] != identity or expected['runtime'] != r:
        raise ValueError('shared identity drift')
    row = {'topology': topology, 'source': source, 'identity': identity, 'runtime': r,
           'parent_gate': gate, 'phases': {}, 'status': 'running'}
    save(output.with_suffix('.probe.json'), row)
    started = time.monotonic()
    _, _, seed = protocol.seeds(topology)

    def persist(name, state):
        save(output.with_name(f'{topology}-{name}-progress.json'),
             {'topology': topology, 'source': source, 'identity': identity, 'phase': name, **state})

    try:
        prefix = optimize(obj, population[:1], (0.,), seed,
                          lambda state: persist('prefix', state))
        row['phases']['prefix'] = prefix
        row['branches'] = branches(prefix['best']['params'], seed).tolist()
        save(output.with_name(f'{topology}-prefix.json'), row)
        for arm in protocol.arms(topology):
            obj, _, identity2 = context(topology, protocol.TAIL_SECONDS)
            if identity2 != identity:
                raise ValueError('tail identity drift')
            sigmas = protocol.NOISE_SIGMAS if arm == 'annealed' else (0.,) * 4
            phase = optimize(obj, row['branches'], sigmas, seed + 100,
                             lambda state: persist(arm, state), inherited=prefix['best'])
            row['phases'][arm] = phase
            save(output.with_name(f'{topology}-{arm}.json'), row)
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
    p.add_argument('--topology', type=int, choices=protocol.TOPOLOGIES)
    p.add_argument('--probe', type=Path)
    run(**vars(p.parse_args()))

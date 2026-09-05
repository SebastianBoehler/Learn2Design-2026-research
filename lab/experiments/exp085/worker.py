"""Fresh-process profile worker with zero-evaluation identity binding."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
import traceback
import jax
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance
from . import protocol
from .identity import require_source
from .optimizer import optimize
from .process_gate import require_gpu_free_processes


def runtime():
    r = collect_runtime_provenance()
    validate_runtime_provenance(r, expected_evaluator=protocol.EXPECTED_EVALUATOR)
    j = r['jax']
    if not (j['enable_x64'] and j['default_backend'] == 'gpu' and len(j['devices']) == 1
            and j['devices'][0]['device_kind'] == protocol.GPU_KIND):
        raise ValueError('runtime mismatch')
    return r


def prepare(topology):
    i = protocol.TOPOLOGIES.index(topology)
    objective = Objective(UIFOProblem(topology_seed=topology), max_time=protocol.SECONDS,
        save=['batched_loss', 'batched_is_feasible'], verbose=0, display_mode='log')
    objective.set_space_mode(True)
    objective.set_seed(85101 + i)
    population = np.asarray(objective.random_params_unbounded(16, rng_key=jax.random.PRNGKey(85201 + i)))
    base = {'problem_spec': objective.problem_spec, 'bounds': np.asarray(objective.bounds).tolist(),
            'optimization_pairs': [list(p) for p in objective.optimization_pairs]}
    identity = {'base_hash': hashlib.sha256(json.dumps(base, sort_keys=True, default=str).encode()).hexdigest(),
                'population_sha256': hashlib.sha256(population.tobytes()).hexdigest(),
                'fork_fingerprints': [hashlib.sha256(row.tobytes()).hexdigest() for row in population],
                'optimizer_seed': 85101 + i, 'proposal_seed': 85201 + i}
    if objective.eval_count != 0 or not np.isfinite(population).all():
        raise ValueError('invalid preclock preparation')
    return objective, population, identity


def run(topology, size, output, probe, source):
    started = time.monotonic()
    require_source(source)
    task = protocol.task_id(topology, size)
    if output.exists():
        raise ValueError('existing worker result')
    expected = json.loads(probe.read_text())
    parent_gate = require_gpu_free_processes((os.getppid(), expected['probe_pid']))
    r = runtime()
    objective, population, identity = prepare(topology)
    if expected['source'] != source or expected['identities'][str(topology)] != identity:
        raise ValueError('source/proposal probe mismatch')
    row = {'task_id': task, 'source': source, 'runtime': r, 'identity': identity,
           'parent_gate': parent_gate, 'topology': topology, 'size': size, 'budget_seconds': protocol.SECONDS}
    write_json_durable(output.with_suffix('.probe.json'), row)
    try:
        row.update(optimize(objective, population[:size]))
        row['status'] = 'success'
    except Exception:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        row['worker_seconds'] = time.monotonic() - started
        write_json_durable(output, row)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--topology', type=int, required=True)
    p.add_argument('--size', type=int, required=True)
    p.add_argument('--source', required=True)
    for k in ('output', 'probe'):
        p.add_argument('--' + k, type=Path, required=True)
    run(**vars(p.parse_args()))

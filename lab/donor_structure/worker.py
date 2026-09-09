"""Isolated GPU probe or one25-minute native prefix with preserved4h scheduling."""
import argparse
import json
import os
from pathlib import Path
import time
import traceback
import h5py
import numpy as np
from lab.parallel_context import prepare
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance
from lab.public_reference.worker import load, trace
from lab.public_reference.phases import mechanism_failures
from . import protocol
from .identity import ASSETS, require_source
from .prefix import PrefixObjective
from .transform import instrument, array_hash


def run(output, source, topology, method=None, probe=None):
    require_source(source)
    if output.exists():
        raise ValueError('existing output')
    runtime = collect_runtime_provenance()
    validate_runtime_provenance(runtime, expected_evaluator=protocol.EVALUATOR)
    jax_runtime = runtime['jax']
    if not (jax_runtime['enable_x64'] and jax_runtime['default_backend'] == 'gpu'
            and len(jax_runtime['devices']) == 1
            and jax_runtime['devices'][0]['device_kind'] == protocol.GPU):
        raise ValueError('GPU runtime mismatch')
    optimizer_seed, proposal_seed, permutation_seed = protocol.seeds(topology)
    obj, _, identity = prepare(topology, optimizer_seed, proposal_seed, protocol.SECONDS)
    native, module = load('rank4')
    if method is None:
        with h5py.File(ASSETS/'dataset.h5', 'r') as data:
            topologies = {value.decode() if isinstance(value, bytes) else str(value)
                          for value in data['entries']['topology_string'][:]}
        target = obj.problem_spec['params']['topology']
        if target in topologies:
            raise ValueError('target topology overlaps donor corpus')
        index = module.WarmStartIndex(ASSETS/'dataset.h5', size=None)
        try:
            eligible = {value for value in index.topo_list if len(value) == len(target)}
            if not index._key_cache or not eligible.issubset(index._key_cache):
                raise ValueError('canonical donor coverage incomplete')
        finally:
            index.close()
        save(output, dict(source=source, topology=topology, identity=identity, runtime=runtime,
                          probe_pid=os.getpid(), objective_evaluations=int(obj.eval_count),
                          corpus_overlap=False, canonical_coverage=True,
                          schedule_seconds=protocol.SCHEDULE_SECONDS, scored_cap=protocol.SECONDS))
        return
    expected = json.loads(probe.read_text())
    gate = require_gpu_free_processes((os.getppid(), expected['probe_pid']))
    if expected['identity'] != identity or expected['runtime'] != runtime or expected['source'] != source:
        raise ValueError('probe drift')
    artifacts = output.parent / (method + '-artifacts')
    artifacts.mkdir(exist_ok=False)
    algo = instrument(type(native), method, permutation_seed, artifacts)
    row = dict(source=source, topology=topology, identity=identity, runtime=runtime,
               method=method, parent_gate=gate, entry_eval_count=int(obj.eval_count),
               schedule_seconds=protocol.SCHEDULE_SECONDS, scored_cap=protocol.SECONDS,
               permutation_seed=permutation_seed)
    save(output.with_suffix('.probe.json'), row)
    original_log = obj._log  # Observation only; all evaluations stay on the real Objective.
    last_progress = time.monotonic()

    def logged(*args, **kwargs):
        nonlocal last_progress
        failures = mechanism_failures(algo.phase_log)
        if failures:
            raise RuntimeError('native mechanism failed: ' + repr(failures))
        if 'first_evaluation_sha256' not in row:
            parameters = np.asarray(args[0] if args else kwargs['params'])
            row['first_evaluation_sha256'] = array_hash(parameters)
            row['first_evaluation_shape'] = list(parameters.shape)
            algo._artifact('first-batch', parameters=parameters)
        result = original_log(*args, **kwargs)
        if time.monotonic() - last_progress >= 60:
            save(output.with_suffix('.progress.json'), dict(source=source, topology=topology,
                 method=method, eval_count=int(obj.eval_count), seconds=float(obj.time_elapsed)))
            last_progress = time.monotonic()
        return result

    obj._log = logged
    started = time.monotonic()
    try:
        algo.optimize(PrefixObjective(obj), random_seed=optimizer_seed)
        row['status'] = 'success'
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        row.update(wall_seconds=time.monotonic()-started, scored_seconds=float(obj.time_elapsed),
                   eval_count=int(obj.eval_count), trace=trace(obj), phase_log=algo.phase_log,
                   diagnostic=algo.diagnostic, artifact_directory=artifacts.name)
        save(output, row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source', required=True)
    parser.add_argument('--topology', type=int, choices=protocol.TOPOLOGIES, required=True)
    parser.add_argument('--method', choices=protocol.METHODS)
    parser.add_argument('--probe', type=Path)
    run(**vars(parser.parse_args()))

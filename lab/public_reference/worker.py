"""One isolated native method or zero-evaluation allocation probe."""
import argparse
import importlib.util
import hashlib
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
from . import protocol
from .identity import ASSETS, require_source
from .phases import mechanism_failures


def load(method):
    native = 'rank4' if method in protocol.RANK4_METHODS else method
    filename = 'rank4_compatible' if native == 'rank4' else native
    spec = importlib.util.spec_from_file_location('native_' + method, ASSETS/(filename+'.py'))
    if method == 'rank4_logit_diversity':
        from .logit_diversity import load as load_variant
        mod, fork = load_variant(ASSETS/(filename+'.py'))
        mod.source_fork = fork
    else:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    cls = {'rank4': 'ParallelAdamSubmission', 'rank14': 'BatchedRestartAdam', 'control': 'MyAlgorithm'}[native]
    kwargs = {'lr_final_frac': 1.0} if method == 'rank4_fixed_lr' else {}
    if method == 'rank4_current_selection':
        kwargs = {'select_rule': 'current'}
    return getattr(mod, cls)(**kwargs), mod


def trace(obj):
    rows = []
    for losses, feasible, seconds in zip(obj.loss_history, obj.is_feasible_history, obj.time_steps, strict=True):
        a = np.asarray(losses).reshape(-1)
        b = np.asarray(feasible).reshape(-1)
        rows.append(dict(seconds=float(seconds), losses=[float(x) if np.isfinite(x) else None for x in a],
                         feasible=[bool(x) for x in b]))
    return rows


def run(output, source, topology, method=None, probe=None):
    require_source(source)
    if output.exists():
        raise ValueError('existing output')
    r = collect_runtime_provenance()
    validate_runtime_provenance(r, expected_evaluator=protocol.EVALUATOR)
    j = r['jax']
    if not (j['enable_x64'] and j['default_backend'] == 'gpu' and len(j['devices']) == 1
            and j['devices'][0]['device_kind'] == protocol.GPU):
        raise ValueError('runtime mismatch')
    opt, proposal = protocol.seeds(topology)
    obj, initial, identity = prepare(topology, opt, proposal, protocol.SECONDS)
    if topology in protocol.FRESH_BASES and identity['base_hash'] != protocol.FRESH_BASES[topology]:
        raise ValueError('fresh development base differs from metadata preregistration')
    if method is None:
        with h5py.File(ASSETS/'dataset.h5', 'r') as h:
            topos = {x.decode() if isinstance(x, bytes) else str(x) for x in h['entries']['topology_string'][:]}
        if obj.problem_spec['params']['topology'] in topos:
            raise ValueError('development topology overlaps donor corpus')
        algo, mod = load('rank4')
        index = mod.WarmStartIndex(ASSETS/'dataset.h5', size=None)
        eligible = {t for t in index.topo_list if len(t) == len(obj.problem_spec['params']['topology'])}
        if not index._key_cache or not eligible.issubset(index._key_cache):
            raise ValueError('canonical donor coverage incomplete')
        index.close()
        save(output, dict(source=source, topology=topology, identity=identity, runtime=r,
                          probe_pid=os.getpid(), objective_evaluations=int(obj.eval_count),
                          corpus_overlap=False, canonical_coverage=True))
        return
    expected = json.loads(probe.read_text())
    gate = require_gpu_free_processes((os.getppid(), expected['probe_pid']))
    if expected['identity'] != identity or expected['runtime'] != r or expected['source'] != source:
        raise ValueError('probe drift')
    row = dict(source=source, topology=topology, identity=identity, runtime=r,
               method=method, parent_gate=gate, entry_eval_count=int(obj.eval_count))
    save(output.with_suffix('.probe.json'), row)
    original = obj._log  # Harness observation only; native Objective evaluation/logging is unchanged.
    last = time.monotonic()
    captured_checkpoints = set()

    def logged(*args, **kwargs):
        nonlocal last
        if method in protocol.RANK4_METHODS and mechanism_failures(algo.phase_log):
            raise RuntimeError('native rank4 mechanism failed: ' + repr(algo.phase_log[-5:]))
        if 'first_evaluation_sha256' not in row:
            params = args[0] if args else kwargs['params']
            row['first_evaluation_sha256'] = hashlib.sha256(np.asarray(params).tobytes()).hexdigest()
        result = original(*args, **kwargs)
        if method in protocol.RANK4_METHODS or method == 'control':
            for cutoff in (3600, 7200):
                if obj.time_elapsed >= cutoff and cutoff not in captured_checkpoints:
                    save(output.with_name(output.stem + f'.checkpoint-{cutoff}.json'),
                         dict(row, status='partial', cutoff_seconds=cutoff,
                              scored_seconds=float(obj.time_elapsed),
                              eval_count=int(obj.eval_count), trace=trace(obj)))
                    captured_checkpoints.add(cutoff)
        if time.monotonic() - last >= 60:
            save(output.with_suffix('.progress.json'), dict(source=source, topology=topology,
                 method=method, eval_count=int(obj.eval_count), seconds=float(obj.time_elapsed)))
            last = time.monotonic()
        return result

    obj._log = logged
    algo, module = load(method)
    if method in ('rank4', 'rank4_logit_diversity'):
        from .screen_audit import install
        install(algo, output, row)
        digest = hashlib.sha256((ASSETS/'rank4_compatible.py').read_bytes()).hexdigest()
        row['algorithm_source'] = getattr(module, 'source_fork',
            {'original_sha256': digest, 'fork_sha256': digest, 'changed_expressions': 0})
    started = time.monotonic()
    try:
        # Public defaults own their starts; control uses its original seeded draw.
        algo.optimize(obj, random_seed=opt)
        row['status'] = 'success'
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        audit_error = None
        if row.get('status') == 'success' and 'screen_audit' in row:
            from .screen_audit import verify
            try:
                row['screen_audit']['validation'] = verify(row, output, digest)
            except Exception as error:
                audit_error = error
                row.update(status='failed', error=traceback.format_exc())
        row.update(wall_seconds=time.monotonic()-started, scored_seconds=float(obj.time_elapsed),
                   eval_count=int(obj.eval_count), trace=trace(obj), phase_log=getattr(algo, 'phase_log', []))
        save(output, row)
        if audit_error is not None:
            raise audit_error


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    p.add_argument('--topology', type=int, choices=protocol.TOPOLOGIES, required=True)
    p.add_argument('--method', choices=protocol.METHODS)
    p.add_argument('--probe', type=Path)
    run(**vars(p.parse_args()))

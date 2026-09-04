"""Exact submission with optional first-32 gradient/parameter observation."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import traceback

import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

ROOT = Path(__file__).resolve().parents[3]
CONTROL = ROOT / '.weco/overnight_a100/submission_candidate_archive20_archive60/submission.py'
CONTROL_SHA = '97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8'
BASE = '7336b798e0c6f3504af1158f6b8c3bfc903362cb0cb9281d7cb94ac005e9b35e'
FORK = 'f0c4dcd485020d38e6d8c7d0e131979f3a24f91758dcfe092d9ade39bbd74479'


def array_hash(value):
    return hashlib.sha256(np.ascontiguousarray(np.asarray(value, dtype=np.float64)).tobytes()).hexdigest()


def run(output: Path, instrumented: bool, repeat: int):
    if output.exists():
        raise RuntimeError('refusing to overwrite a diagnostic row')
    subprocess.run(['sha256sum', '-c', 'source.sha256'], check=True, stdout=subprocess.DEVNULL)
    if hashlib.sha256(CONTROL.read_bytes()).hexdigest() != CONTROL_SHA:
        raise RuntimeError('control source drift')
    runtime = collect_runtime_provenance()
    devices = runtime['jax']['devices']
    if runtime['jax']['default_backend'] != 'gpu' or len(devices) != 1 or 'A100' not in devices[0]['device_kind']:
        raise RuntimeError('requires one A100')
    objective = Objective(UIFOProblem(topology_seed=320), max_time=300,
                          save=['batched_loss', 'batched_is_feasible'], verbose=0, display_mode='log')
    objective.set_space_mode(True)
    objective.set_seed(75101)
    initial = np.asarray(objective.random_params_unbounded(), dtype=np.float64)
    base = hashlib.sha256(json.dumps({'problem_spec': objective.problem_spec,
        'bounds': np.asarray(objective.bounds, dtype=np.float64).tolist(),
        'optimization_pairs': [list(p) for p in objective.optimization_pairs]},
        sort_keys=True, default=str).encode()).hexdigest()
    assert base == BASE and array_hash(initial) == FORK and objective.eval_count == 0
    metadata = {'experiment': 'EXP-083', 'repeat': repeat, 'instrumented': instrumented,
        'topology_seed': 320, 'optimizer_seed': 75101, 'base_hash': base,
        'fork_state_fingerprint': array_hash(initial), 'control_sha256': CONTROL_SHA,
        'source_manifest_sha256': hashlib.sha256(Path('source.sha256').read_bytes()).hexdigest(),
        'runtime': runtime, 'promotion_authorized': False}
    write_json_durable(output.with_suffix('.probe.json'), metadata)
    observed = []
    original = objective.value_and_grad_aux
    if instrumented:
        def observe(params):
            loss, grads, aux = original(params)
            if len(observed) < 32:
                observed.append({'eval_count': int(objective.eval_count),
                    'elapsed_seconds': float(objective.time_elapsed),
                    'params_hash': array_hash(params), 'grads_hash': array_hash(grads),
                    'params': np.asarray(params).tolist(), 'grads': np.asarray(grads).tolist(),
                    'loss': float(np.asarray(loss))})
            return loss, grads, aux
        objective.value_and_grad_aux = observe
    spec = importlib.util.spec_from_file_location('submission48', CONTROL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        module.MyAlgorithm().optimize(objective, init_params=initial, random_seed=75101)
        trace = [{'eval_count': i, 'loss': float(np.asarray(l).reshape(-1)[0]),
                  'feasible': bool(np.asarray(f).reshape(-1)[0]),
                  'elapsed_seconds': float(np.asarray(t).reshape(-1)[-1])}
                 for i, (l, f, t) in enumerate(zip(objective.loss_history,
                 objective.is_feasible_history, objective.time_steps, strict=True), 1)]
        assert len(trace) == objective.eval_count and objective.time_elapsed >= 300
        write_json_durable(output, metadata | {'status': 'success', 'trace': trace,
            'observations': observed, 'scored_seconds': float(objective.time_elapsed)})
    except BaseException:
        write_json_durable(output, metadata | {'status': 'failed', 'error': traceback.format_exc()})
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--repeat', type=int, choices=range(12), required=True)
    parser.add_argument('--instrumented', action='store_true')
    run(**vars(parser.parse_args()))

"""GPU check that the clean package behaves like the submitted N366 archive.

1. Official validator `--run-local` on the clean ZIP (subprocess, before this
   process touches the GPU), exactly the organizers' loading path.
2. Original N366 and the clean module, each loaded the way the evaluator loads
   `submission.py`, run on the same retired Round 3 case and optimizer seed.
   Logged evaluations are compared bitwise in order. Wall-clock-driven phase
   decisions make long runs diverge, so the decisive quantity is the length of
   the identical prefix (donor screen and first Adam steps) plus the phase logs.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import inspect
import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path


def run_validator(validator, zip_path, seconds):
    started = time.time()
    proc = subprocess.run([sys.executable, str(validator), str(zip_path), '--run-local',
                           '--max-time-seconds', str(seconds)], capture_output=True, text=True)
    lines = [ln for ln in (proc.stdout + proc.stderr).splitlines() if 'warn' not in ln.lower()]
    return dict(returncode=proc.returncode, seconds=time.time() - started, tail=lines[-25:])


@contextlib.contextmanager
def archive_root(path):
    previous = Path.cwd()
    sys.path.insert(0, str(path))
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)
        sys.path.remove(str(path))


def load_class(root):
    from dfbench import OptimizationAlgorithm
    name = f'_equiv_{secrets.token_hex(6)}'
    spec = importlib.util.spec_from_file_location(name, Path(root) / 'submission.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    classes = [v for v in vars(module).values() if inspect.isclass(v) and v is not OptimizationAlgorithm
               and v.__module__ == name and issubclass(v, OptimizationAlgorithm)]
    if len(classes) != 1:
        raise RuntimeError(f'{root}: {len(classes)} OptimizationAlgorithm subclasses')
    return classes[0]


def run_arm(root, case, seconds):
    import numpy as np
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    from lab.r3_replay.seeds import R3_SEEDS
    topology_seed, optimizer_seed = R3_SEEDS[case]
    with archive_root(root):
        algorithm = load_class(root)()
        obj = Objective(UIFOProblem(size=3, topology_seed=topology_seed), max_time=seconds, verbose=0,
                        save_batched_params_history=True,
                        save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
        algorithm.optimize(obj, random_seed=optimizer_seed)
    rows = [(np.asarray(p, float), np.asarray(l, float)) for p, l in zip(obj.params_history, obj.loss_history)
            if p is not None and l is not None]
    phases = list(getattr(algorithm, 'phase_log', None) or getattr(getattr(algorithm, 'algorithm', None), 'phase_log', []))
    feasible = [np.asarray(f, bool) for f in obj.is_feasible_history if f is not None]
    best = min((float(np.min(np.where(f, l, np.inf))) for (_, l), f in zip(rows, feasible)), default=None)
    return rows, phases, dict(evals=int(obj.eval_count), logged_batches=len(rows), best=best)


def identical_prefix(a, b):
    import numpy as np
    n = 0
    for (pa, la), (pb, lb) in zip(a, b):
        if pa.shape != pb.shape or not (np.array_equal(pa, pb) and np.array_equal(la, lb, equal_nan=True)):
            break
        n += 1
    return n


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n366', type=Path, required=True, help='extracted original N366 archive')
    parser.add_argument('--clean', type=Path, required=True, help='extracted clean package')
    parser.add_argument('--zip', type=Path, required=True)
    parser.add_argument('--validator', type=Path, required=True)
    parser.add_argument('--case', type=int, default=0)
    parser.add_argument('--seconds', type=float, default=300)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    result = dict(validator=run_validator(args.validator, args.zip, args.seconds))
    args.out.write_text(json.dumps(result, indent=1))
    from jax import config
    config.update('jax_enable_x64', True)
    original, original_phases, result['original'] = run_arm(args.n366.resolve(), args.case, args.seconds)
    clean, clean_phases, result['clean'] = run_arm(args.clean.resolve(), args.case, args.seconds)
    k = identical_prefix(original, clean)
    first_divergent = None
    if k < min(len(original), len(clean)):
        first_divergent = dict(index=k, original_loss=original[k][1].tolist()[:8], clean_loss=clean[k][1].tolist()[:8])
    result.update(identical_prefix_batches=k,
                  identical_prefix_evals=int(sum(len(l.reshape(-1)) for _, l in original[:k])),
                  first_divergent=first_divergent,
                  phase_logs_equal_first_n=next((i for i, (x, y) in enumerate(zip(original_phases, clean_phases))
                                                 if x != y), min(len(original_phases), len(clean_phases))),
                  original_phases=original_phases[:40], clean_phases=clean_phases[:40])
    args.out.write_text(json.dumps(result, indent=1))
    print(json.dumps({k: result[k] for k in ('identical_prefix_batches', 'identical_prefix_evals', 'original', 'clean')}))


if __name__ == '__main__':
    main()

"""One scored run of a built package (`<root>/<name>/submission.py`) on a retired
Round 3 case, loaded exactly as the evaluator loads it. Output matches
lab.r3_replay.diag results so lab.r3_replay.review-style comparisons apply."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.r3_replay.diag import best_feasible, curve
from lab.r3_replay.seeds import R3_SEEDS

from .equivalence import archive_root, load_class


KEY_PHASES = ('pt:', 'sh:', 'ma:', 'screen:', 'warmstart_built_in', 'chunk_size=')


def run(package, case, seconds, out, seed_offset=0, topology_seed=None, optimizer_seed=None):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    if topology_seed is None:  # retired Round 3 case
        topology_seed, optimizer_seed = R3_SEEDS[case]
        optimizer_seed += 1000003 * seed_offset  # same convention as lab.r3_replay.diag
    with archive_root(package):
        algorithm = load_class(package)()
        obj = Objective(UIFOProblem(size=3, topology_seed=topology_seed), max_time=seconds, verbose=0,
                        save_batched_params_history=True,
                        save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
        started = time.time()
        algorithm.optimize(obj, random_seed=optimizer_seed)
        wall = time.time() - started
    loss, zbest, t_best = best_feasible(obj)
    pts = curve(obj)
    result = dict(case=None if case < 0 else case + 1, variant=package.name, seed_offset=seed_offset, topology_seed=topology_seed,
                  optimizer_seed=optimizer_seed, budget_seconds=seconds, wall_seconds=wall,
                  eval_count=int(obj.eval_count), best_feasible_loss=loss, best_seconds=t_best,
                  at={m: min([b for t, b in pts if t <= 60 * m], default=None)
                      for m in (5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240)},
                  curve=pts, phase_log=[s for s in algorithm.phase_log if not s.startswith('donor ')][-80:],
                  key_phases=[s for s in algorithm.phase_log if s.startswith(KEY_PHASES)])
    if zbest is not None:
        import jax.numpy as jnp
        result['best_bounded'] = np.asarray(obj._map_unbounded_to_bounded(jnp.asarray(zbest)), float).tolist()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--case', type=int, default=-1, help='0-based Round 3 case index (-1: custom seeds)')
    parser.add_argument('--topology-seed', type=int)
    parser.add_argument('--optimizer-seed', type=int)
    parser.add_argument('--seconds', type=float, default=14400)
    parser.add_argument('--seed-offset', type=int, default=0)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if (args.case < 0) != (args.topology_seed is not None and args.optimizer_seed is not None):
        parser.error('give either --case or both --topology-seed and --optimizer-seed')
    r = run(args.package.resolve(), args.case, args.seconds, args.out, args.seed_offset,
            args.topology_seed, args.optimizer_seed)
    print(json.dumps({k: r[k] for k in ('case', 'variant', 'eval_count', 'best_feasible_loss', 'at')}))


if __name__ == '__main__':
    main()

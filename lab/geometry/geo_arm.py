"""One scored geometry arm on a retired Round 3 case: N for split*budget, then a
curvature/boundary second phase on N's eight best chains (lab.geometry.second_phase).

Every arm of one case shares N's seed, so phase 1 is common and the arms differ
only in what they do with the remaining clock ('adam' is the paired control).
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.nls.phase import ChainRecorder, PhaseObjective
from lab.r3_replay.diag import best_feasible, curve
from lab.r3_replay.seeds import R3_SEEDS
from lab.r3_replay.variants import load

from .second_phase import METHODS


def run(case, method, split, seconds, assets, out):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    topology_seed, optimizer_seed = R3_SEEDS[case]
    problem = UIFOProblem(size=3, topology_seed=topology_seed)
    obj = Objective(problem, max_time=seconds, verbose=0, save_batched_params_history=True,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    recorder = ChainRecorder(16)
    algorithm = load(assets, 'N')
    started = time.time()
    algorithm.optimize(PhaseObjective(obj, split * seconds, recorder), random_seed=optimizer_seed)
    phase1_seconds, phase1 = float(obj.time_elapsed), best_feasible(obj)[0]
    parents, pm = recorder.parents(8)
    result = dict(case=case + 1, method=method, split=split, budget_seconds=seconds,
                  topology_seed=topology_seed, optimizer_seed=optimizer_seed,
                  phase1_seconds=phase1_seconds, phase1_best=phase1, parent_merits=pm)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix('.phase1.json').write_text(json.dumps(result, indent=1))
    rounds = []
    if len(parents) == 8 and not obj.budget_exceeded:
        try:
            result['phase2'] = METHODS[method](obj, np.stack(parents), log=rounds.append)
        except Exception as error:  # keep the scored history; report the method failure
            result['phase2_error'] = repr(error)
    else:
        result['phase2_skipped'] = f'parents={len(parents)} budget_exceeded={obj.budget_exceeded}'
    loss, zbest, t_best = best_feasible(obj)
    pts = curve(obj)
    result.update(best_feasible_loss=loss, best_seconds=t_best, eval_count=int(obj.eval_count),
                  wall_seconds=time.time() - started, rounds=rounds[-200:], curve=pts[-400:],
                  at={m: min([b for t, b in pts if t <= 60 * m], default=None)
                      for m in (5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240)},
                  phase_log=list(algorithm.phase_log)[-30:])
    if zbest is not None:  # exact active mapping, after scoring
        import jax.numpy as jnp
        result['best_bounded'] = np.asarray(obj._map_unbounded_to_bounded(jnp.asarray(zbest)), float).tolist()
    out.write_text(json.dumps(result, indent=1))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', type=int, required=True, help='0-based Round 3 case index')
    parser.add_argument('--method', choices=sorted(METHODS), required=True)
    parser.add_argument('--split', type=float, default=0.25)
    parser.add_argument('--seconds', type=float, required=True)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    r = run(args.case, args.method, args.split, args.seconds, args.assets, args.out)
    print(json.dumps({k: r.get(k) for k in ('case', 'method', 'phase1_best', 'best_feasible_loss', 'eval_count')}))


if __name__ == '__main__':
    main()

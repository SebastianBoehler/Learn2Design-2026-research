"""One scored NLS arm on a retired Round 3 case: N for split*budget, then ILS."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from lab.r3_replay.diag import best_feasible, curve
from lab.r3_replay.seeds import R3_SEEDS
from lab.r3_replay.variants import load

from . import ils
from .phase import ChainRecorder, PhaseObjective


def run(case, split, seconds, assets, out, steps=80):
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
    phase1_seconds = float(obj.time_elapsed)
    phase1 = best_feasible(obj)[0]
    rounds = []
    parents, pm = recorder.parents(8)
    result = dict(case=case + 1, split=split, budget_seconds=seconds, topology_seed=topology_seed,
                  optimizer_seed=optimizer_seed, phase1_seconds=phase1_seconds, phase1_best=phase1,
                  parents=len(parents), parent_merits=pm, phase_log=list(algorithm.phase_log)[-30:])
    if len(parents) == 8 and not obj.budget_exceeded:
        result['ils'] = ils.run(obj, parents, pm, seed=optimizer_seed, steps=steps, log=rounds.append)
    else:
        result['ils_skipped'] = f'parents={len(parents)} budget_exceeded={obj.budget_exceeded}'
    loss, _, t_best = best_feasible(obj)
    result.update(best_feasible_loss=loss, best_seconds=t_best, eval_count=int(obj.eval_count),
                  wall_seconds=time.time() - started, curve=curve(obj)[-400:], rounds=rounds[-200:])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', type=int, required=True)
    parser.add_argument('--split', type=float, required=True)
    parser.add_argument('--seconds', type=float, required=True)
    parser.add_argument('--steps', type=int, default=80)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    r = run(args.case, args.split, args.seconds, args.assets, args.out, args.steps)
    print(json.dumps({k: r.get(k) for k in ('case', 'split', 'phase1_best', 'best_feasible_loss', 'eval_count')}))


if __name__ == '__main__':
    main()

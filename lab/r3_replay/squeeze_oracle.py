"""Upper bound on frequency-dependent squeezing for a saved design.

For each squeezer, scan its angle and take, at every frequency, the best
sensitivity over angles: the loss an ideal filter cavity could reach if only
that squeezer's angle rotated with frequency.  Research diagnostic only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from .seeds import R3_SEEDS


def oracle(case, x, angles=24):
    import jax
    jax.config.update('jax_enable_x64', True)
    import jax.numpy as jnp
    from dfbench.problems import UIFOProblem
    problem = UIFOProblem(size=3, topology_seed=R3_SEEDS[case][0])
    names = [q[1] if isinstance(q[0], str) else q[0][1] for q in problem.optimization_pairs]
    comps = [q[0] if isinstance(q[0], str) else q[0][0] for q in problem.optimization_pairs]
    target = np.asarray(problem._target_sensitivities).ravel()
    sens = lambda p: np.asarray(problem.calculate_sensitivity(jnp.asarray(p))).ravel()
    base = np.log10(sens(x) / target)
    rows = []
    for j, (c, n) in enumerate(zip(comps, names)):
        if n != 'angle':
            continue
        grid = np.linspace(-90, 90, angles, endpoint=False)
        curves = []
        for a in grid:
            p = np.array(x, float); p[j] = a
            curves.append(np.log10(sens(p) / target))
        curves = np.stack(curves)
        rows.append(dict(squeezer=c, best_fixed=float(curves.mean(axis=1).min()),
                         oracle=float(curves.min(axis=0).mean()),
                         spread=float((curves.max(axis=0) - curves.min(axis=0)).mean())))
        print(json.dumps(rows[-1]), flush=True)
    return dict(case=case + 1, base=float(base.mean()), squeezers=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('result', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    r = json.loads(args.result.read_text())
    out = oracle(r['case'] - 1, r['best_bounded'])
    args.out.write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == '__main__':
    main()

"""One-coordinate global scans of a saved design (moves no local method can make).

Tunings: uniform grid over the full bound range (~1 degree) plus a fine refinement around the
best coarse points (resonances are narrow periodic peaks; off resonance the
gradient is nearly flat).  Reflectivity: grid in log-transmission, including
"open" (R ~ 0) and "closed" (R -> 1).  Mass, length and power: log grids over the
bounds.  Tunings of absent mirrors (R < 1e-6, no effect) are skipped.

Each row reports the best feasible loss over the scan for that coordinate with
all other coordinates fixed.  A sweep with gains far beyond the ~1e-3 local
(Newton/L-BFGS) gains means a resonance-scan operator is a genuinely new move.
Research measurement on the public problem function, never part of a submission.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.r3_replay.seeds import R3_SEEDS


def grids(name, lo, hi, value, coarse):
    if name in ('tuning', 'angle'):
        g = np.linspace(lo, hi, 2 * coarse - 1)  # full range: beamsplitter periods exceed 180 deg
    elif name == 'reflectivity':
        g = np.concatenate([[lo], 1.0 - np.logspace(0, -9, coarse - 2), [hi]])
    elif name == 'db':
        g = np.linspace(lo, hi, 11)
    else:
        g = np.geomspace(max(lo, 1e-3 * hi), hi, coarse // 2)
    return np.clip(np.unique(np.append(g, value)), lo, hi)


def scan(problem, x, coarse=181, refine=16, chunk=8, props=('tuning', 'reflectivity', 'length', 'mass', 'power')):
    import jax
    import jax.numpy as jnp
    lb, ub = (np.asarray(b, float) for b in problem.bounds)
    names = [q[1] if isinstance(q[0], str) else q[0][1] for q in problem.optimization_pairs]
    comps = [q[0] if isinstance(q[0], str) else q[0][0] for q in problem.optimization_pairs]
    f = jax.jit(jax.vmap(problem.objective_function_aux))

    def ev(X):
        L, F = [], []
        for i in range(0, len(X), chunk):
            block = X[i:i + chunk]
            pad = chunk - len(block)  # fixed batch shape: one compilation
            l, a = f(jnp.asarray(np.concatenate([block, np.repeat(block[-1:], pad, 0)])))
            L.append(np.asarray(l)[:len(block)]); F.append(np.asarray(a['is_feasible'])[:len(block)])
        L, F = np.concatenate(L), np.concatenate(F)
        return np.where(F & np.isfinite(L), L, np.inf)

    l0 = float(ev(x[None])[0])
    refl = {c: x[i] for i, (c, n) in enumerate(zip(comps, names)) if n == 'reflectivity'}
    rows, evals, t0 = [], 0, time.time()
    for i, (c, n) in enumerate(zip(comps, names)):
        if n not in props or (n == 'tuning' and refl.get(c, 1.0) < 1e-6):
            continue
        g = grids(n, lb[i], ub[i], x[i], coarse)
        X = np.repeat(x[None], len(g), 0); X[:, i] = g
        L = ev(X); evals += len(g)
        if n in ('tuning', 'angle') and refine:
            step = g[1] - g[0]
            fine = np.concatenate([np.linspace(v - step, v + step, refine) for v in g[np.argsort(L)[:3]]])
            fine = np.clip(fine, lb[i], ub[i])
            Xf = np.repeat(x[None], len(fine), 0); Xf[:, i] = fine
            Lf = ev(Xf); evals += len(fine)
            g, L = np.concatenate([g, fine]), np.concatenate([L, Lf])
        k = int(np.argmin(L))
        rows.append(dict(index=i, component=c, property=n, value=float(x[i]), best_value=float(g[k]),
                         best_loss=float(L[k]), gain=float(L[k] - l0), feasible_fraction=float(np.isfinite(L).mean())))
    rows.sort(key=lambda r: r['gain'])
    return dict(loss=l0, evals=evals, seconds=time.time() - t0, rows=rows,
                best_gain=rows[0]['gain'] if rows else 0.0,
                gain_by_property={p: min([r['gain'] for r in rows if r['property'] == p], default=None) for p in props})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('results', type=Path, nargs='+', help='diag result.json files with best_bounded')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--coarse', type=int, default=181)
    parser.add_argument('--chunk', type=int, default=8)
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    from dfbench.problems import UIFOProblem
    args.out.mkdir(parents=True, exist_ok=True)
    for path in args.results:
        r = json.loads(path.read_text())
        problem = UIFOProblem(size=3, topology_seed=R3_SEEDS[r['case'] - 1][0])
        rep = scan(problem, np.asarray(r['best_bounded'], float), coarse=args.coarse, chunk=args.chunk)
        rep.update(source=str(path), case=r['case'], variant=r['variant'], recorded_loss=r['best_feasible_loss'])
        (args.out / f'{path.parent.name}.json').write_text(json.dumps(rep, indent=1))
        print(json.dumps(dict(case=rep['case'], loss=rep['loss'], evals=rep['evals'], seconds=round(rep['seconds']),
                              best_gain=rep['best_gain'], by_property=rep['gain_by_property'],
                              top=rep['rows'][:3])), flush=True)


if __name__ == '__main__':
    main()

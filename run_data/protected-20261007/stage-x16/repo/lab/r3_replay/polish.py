"""Same-start local-solver comparison on a saved Round 3 design.

From one feasible design, spend a fixed wall-clock budget with either
  lbfgsb: scipy L-BFGS-B on u=(x-lb)/(ub-lb) in [0,1]^n with exact box constraints, or
  adam:   N's late-phase Adam (lr 0.02, betas 0.9/0.99, clip 1) in logit coordinates,
and record the best feasible loss over time.  Research measurement on the public
problem function; it charges all solver time to its own wall clock.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from .seeds import R3_SEEDS


def make(problem):
    import jax
    import jax.numpy as jnp
    lb, ub = (jnp.asarray(b) for b in problem.bounds)
    aux = problem.objective_function_aux

    def total_u(u):
        loss, a = aux(lb + (ub - lb) * u)
        return loss, a

    vg_u = jax.jit(jax.value_and_grad(total_u, has_aux=True))

    def total_z(z):
        return total_u(jax.nn.sigmoid(z))

    vg_z = jax.jit(jax.value_and_grad(total_z, has_aux=True))
    return np.asarray(lb), np.asarray(ub), vg_u, vg_z


class Tracker:
    def __init__(self, seconds):
        self.t0, self.seconds, self.best, self.curve, self.calls = time.time(), seconds, np.inf, [], 0
        self.best_u = None

    def see(self, loss, feasible, u):
        self.calls += 1
        if feasible and np.isfinite(loss) and loss < self.best:
            self.best = float(loss)
            self.best_u = np.asarray(u, float).copy()
            self.curve.append((round(time.time() - self.t0, 2), self.best))

    @property
    def over(self):
        return time.time() - self.t0 > self.seconds


def lbfgsb(vg_u, u0, tracker):
    from scipy.optimize import minimize

    class Stop(Exception):
        pass

    def fun(u):
        if tracker.over:
            raise Stop
        (loss, a), g = vg_u(u)
        loss, g = float(loss), np.asarray(g, float)
        tracker.see(loss, bool(a['is_feasible']), u)
        if not np.isfinite(loss):
            return 1e6, np.zeros_like(u)
        return loss, np.where(np.isfinite(g), g, 0.0)

    u, restarts = np.asarray(u0, float), 0
    while not tracker.over:  # restart when L-BFGS-B converges or stalls
        try:
            res = minimize(fun, u, jac=True, method='L-BFGS-B', bounds=[(0.0, 1.0)] * len(u),
                           options=dict(maxiter=100000, maxcor=20, ftol=1e-15, gtol=1e-12))
            u = res.x if tracker.best_u is None else tracker.best_u
            restarts += 1
        except Stop:
            break
    return dict(restarts=restarts)


def adam(vg_z, u0, tracker, lr=0.02, b1=0.9, b2=0.99, eps=1e-8, clip=1.0):
    c = np.clip(u0, 1e-4, 1 - 1e-4)
    z = np.log(c / (1 - c))
    m = np.zeros_like(z); v = np.zeros_like(z); step = 0
    while not tracker.over:
        step += 1
        (loss, a), g = vg_z(z)
        u = 1 / (1 + np.exp(-z))
        tracker.see(float(loss), bool(a['is_feasible']), u)
        g = np.where(np.isfinite(np.asarray(g, float)), np.asarray(g, float), 0.0)
        g *= min(1.0, clip / (np.linalg.norm(g) + 1e-12))
        m = b1 * m + (1 - b1) * g; v = b2 * v + (1 - b2) * g * g
        z = z - lr * (m / (1 - b1 ** step)) / (np.sqrt(v / (1 - b2 ** step)) + eps)
    return dict(steps=step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=Path, required=True, help='diag result.json with best_bounded')
    parser.add_argument('--method', choices=('lbfgsb', 'adam'), action='append', required=True)
    parser.add_argument('--seconds', type=float, default=600)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    from dfbench.problems import UIFOProblem
    start = json.loads(args.start.read_text())
    problem = UIFOProblem(size=3, topology_seed=R3_SEEDS[start['case'] - 1][0])
    lb, ub, vg_u, vg_z = make(problem)
    u0 = (np.asarray(start['best_bounded']) - lb) / (ub - lb)
    vg_u(u0); vg_z(np.zeros_like(u0))  # compile outside the measured budget
    results = []
    for method in args.method:  # identical start, fresh clock per solver
        tracker = Tracker(args.seconds)
        (l0, a0), _ = vg_u(u0)
        tracker.see(float(l0), bool(a0['is_feasible']), u0)
        info = lbfgsb(vg_u, u0, tracker) if method == 'lbfgsb' else adam(vg_z, u0, tracker)
        results.append(dict(case=start['case'], start_variant=start['variant'], method=method,
                            seconds=args.seconds, start_loss=float(l0), start_feasible=bool(a0['is_feasible']),
                            best=tracker.best, delta=tracker.best - float(l0), calls=tracker.calls,
                            curve=tracker.curve, info=info,
                            best_bounded=None if tracker.best_u is None else (lb + (ub - lb) * tracker.best_u).tolist()))
        args.out.write_text(json.dumps(results, indent=1))
        print(json.dumps({k: results[-1][k] for k in ('case', 'method', 'start_loss', 'best', 'delta', 'calls')}))

if __name__ == '__main__':
    main()

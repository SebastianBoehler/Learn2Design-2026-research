"""Short scored run of N (or a coordinate variant) on one retired Round 3 case,
then physical diagnostics of the best feasible design it found.

Diagnostics run after the scored budget on the public problem function; they are
research measurements, never part of a submission.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from .seeds import R3_SEEDS

PROPS = ('reflectivity', 'tuning', 'mass', 'length', 'power', 'db', 'angle')


def prop_names(pairs):
    return [q[1] if isinstance(q[0], str) else q[0][1] for q in pairs]


def best_feasible(obj):
    """Best feasible (loss, raw params, time) from batched histories."""
    best = (np.inf, None, None)
    for loss, feas, params, t in zip(obj.loss_history, obj.is_feasible_history,
                                     obj.params_history, obj.time_steps):
        if loss is None or feas is None or params is None:
            continue
        loss, feas = np.atleast_1d(np.asarray(loss, float)), np.atleast_1d(np.asarray(feas, bool))
        params = np.asarray(params, float).reshape(len(loss), -1)
        ok = feas & np.isfinite(loss)
        if ok.any():
            i = int(np.argmin(np.where(ok, loss, np.inf)))
            if loss[i] < best[0]:
                best = (float(loss[i]), params[i], float(t))
    return best


def curve(obj):
    out, best = [], np.inf
    for loss, feas, t in zip(obj.loss_history, obj.is_feasible_history, obj.time_steps):
        if loss is None or feas is None:
            continue
        loss, feas = np.atleast_1d(np.asarray(loss, float)), np.atleast_1d(np.asarray(feas, bool))
        ok = feas & np.isfinite(loss)
        if ok.any() and loss[ok].min() < best:
            best = float(loss[ok].min())
            out.append((round(float(t), 2), best))
    return out


def diagnose(problem, x, z, chunk=8):
    import jax
    import jax.numpy as jnp
    lb, ub = (np.asarray(b, float) for b in problem.bounds)
    names = prop_names(problem.optimization_pairs)
    comps = [q[0] if isinstance(q[0], str) else q[0][0] for q in problem.optimization_pairs]
    f = jax.jit(jax.vmap(problem.objective_function_aux))

    def ev(X):
        L, F, S = [], [], []
        for i in range(0, len(X), chunk):
            l, a = f(jnp.asarray(X[i:i + chunk]))
            L.append(np.asarray(l)); F.append(np.asarray(a['is_feasible'])); S.append(np.asarray(a['sensitivity_loss']))
        return np.concatenate(L), np.concatenate(F), np.concatenate(S)

    l0, f0, s0 = ev(x[None])
    u = (x - lb) / (ub - lb)
    report = dict(loss=float(l0[0]), feasible=bool(f0[0]), sensitivity_loss=float(s0[0]), by_property={})
    for p in PROPS:
        k = [i for i, n in enumerate(names) if n == p]
        if k:
            report['by_property'][p] = dict(
                n=len(k), at_lower=float(np.mean(u[k] < 1e-6)), at_upper=float(np.mean(u[k] > 1 - 1e-6)),
                frozen_z=None if z is None else float(np.mean(np.abs(z[k]) > 15)),
                values=[round(float(v), 6) for v in x[k]][:40])
    # Squeezers: each at 10 dB, scan angle; greedy combination.
    angles = np.linspace(-90, 90, 24, endpoint=False)
    db = {comps[i]: i for i, n in enumerate(names) if n == 'db'}
    ang = {comps[i]: i for i, n in enumerate(names) if n == 'angle'}
    xs, best_s = x.copy(), (float(l0[0]) if f0[0] else np.inf)
    rows = []
    for c, kd in db.items():
        X = np.repeat(xs[None], len(angles), 0); X[:, kd] = 10.0
        if c in ang:
            X[:, ang[c]] = angles
        L, F, _ = ev(X)
        Lf = np.where(F, L, np.inf); j = int(np.argmin(Lf))
        rows.append(dict(squeezer=c, db0=float(x[kd]), best=float(Lf[j]), angle=float(angles[j]), feasible=float(F.mean())))
        if Lf[j] < best_s:
            best_s, xs = float(Lf[j]), X[j].copy()
    report['squeeze'] = dict(rows=rows, greedy=best_s)
    # Lasers: joint scaling (power is linear in the field, so optical powers scale too).
    pw = [i for i, n in enumerate(names) if n == 'power']
    scales = np.array([0.25, 0.5, 0.8, 0.9, 1.1, 1.25, 1.6, 2.0, 4.0])
    if pw:
        X = np.repeat(x[None], len(scales), 0)
        X[:, pw] = np.clip(X[:, pw] * scales[:, None], lb[pw], ub[pw])
        L, F, _ = ev(X)
        report['power_scale'] = [dict(scale=float(s), loss=float(a), feasible=bool(b)) for s, a, b in zip(scales, L, F)]
    try:  # per-frequency deficit versus the Voyager reference
        sens = np.asarray(problem.calculate_sensitivity(jnp.asarray(x)))
        target = np.asarray(problem._target_sensitivities)
        report['log10_ratio_by_frequency'] = [round(float(v), 4) for v in np.log10(sens / target).ravel()]
    except Exception as error:  # diagnostic only
        report['log10_ratio_error'] = repr(error)
    return report


def run(case: int, variant: str, seconds: float, assets: Path, out: Path, seed_offset: int = 0):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    from .variants import load
    topology_seed, optimizer_seed = R3_SEEDS[case]
    optimizer_seed += 1000003 * seed_offset  # independent repeat on the same topology
    algorithm = load(assets, variant)
    problem = UIFOProblem(size=3, topology_seed=topology_seed)
    obj = Objective(problem, max_time=seconds, verbose=0, save_batched_params_history=True,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    started = time.time()
    algorithm.optimize(obj, random_seed=optimizer_seed)
    wall = time.time() - started
    loss, zbest, t_best = best_feasible(obj)
    pts = curve(obj)
    result = dict(case=case + 1, variant=variant, seed_offset=seed_offset,
                  topology_seed=topology_seed, optimizer_seed=optimizer_seed,
                  budget_seconds=seconds, wall_seconds=wall, eval_count=int(obj.eval_count),
                  best_feasible_loss=loss, best_seconds=t_best,
                  at={m: min([b for t, b in pts if t <= 60 * m], default=None)
                      for m in (5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240)},
                  curve=pts, phase_log=list(algorithm.phase_log)[-60:])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix('.run.json').write_text(json.dumps(result, indent=1))  # survives diagnostic failure
    if zbest is not None:
        t0 = time.time()
        try:
            x = _bounded(obj, zbest)
            result['best_bounded'] = [float(v) for v in x]
            result['diagnostics'] = diagnose(problem, x, zbest)
        except Exception as error:  # keep the scored run; report the diagnostic failure
            result['diagnostic_error'] = repr(error)
        result['diagnostic_seconds'] = time.time() - t0
    out.write_text(json.dumps(result, indent=1))
    return result


def _bounded(obj, z):
    """Exact active mapping used during the run (research harness, after scoring)."""
    import jax.numpy as jnp
    return np.asarray(obj._map_unbounded_to_bounded(jnp.asarray(z)), float)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', type=int, required=True, help='0-based Round 3 case index')
    parser.add_argument('--variant', default='N')
    parser.add_argument('--seconds', type=float, default=1800)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--seed-offset', type=int, default=0)
    args = parser.parse_args()
    r = run(args.case, args.variant, args.seconds, args.assets, args.out, args.seed_offset)
    print(json.dumps({k: r[k] for k in ('case', 'variant', 'eval_count', 'best_feasible_loss', 'at')}))


if __name__ == '__main__':
    main()

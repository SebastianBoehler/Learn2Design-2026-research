"""Second-order structure of a saved design: is it a strict constrained local minimum?

Works in unit-box coordinates u = (x - lb) / (ub - lb).  Box-active coordinates
(within `tol` of a bound) are held fixed; near-limit hard/soft/detector powers
(ratio > `active_ratio`) are linearised as equality constraints.  On the
remaining tangent space we form the reduced Hessian of the Lagrangian
L = sensitivity_loss + sum(lam_i * power_ratio_i) from exact Hessian-vector
products and verify each predicted move with true evaluations.

Decision use: if every reduced eigenvalue is positive and verified line searches
along negative/Newton directions gain nothing, no curvature-based local method can
move the design and geometry work must target the global (basin) search instead.
Research measurement on the public problem function, never part of a submission.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from lab.r3_replay.seeds import R3_SEEDS


def build(problem):
    import jax
    import jax.numpy as jnp
    lb, ub = (jnp.asarray(b, float) for b in problem.bounds)
    th = problem.power_thresholds
    aux = problem.objective_function_aux

    def parts(u):
        loss, a = aux(lb + (ub - lb) * u)
        pv = a['power_values']
        ratios = jnp.concatenate([pv['hard'].ravel() / th['hard'], pv['soft'].ravel() / th['soft'],
                                  pv['detector'].ravel() / th['detector']])
        return a['sensitivity_loss'], ratios, loss, a['is_feasible']

    sens = lambda u: parts(u)[0]
    grad = jax.jit(jax.grad(sens))
    ratio_jac = jax.jit(jax.jacrev(lambda u: parts(u)[1]))

    def lag(u, lam, idx):
        s, r = parts(u)[:2]
        return s + jnp.dot(lam, r[idx])

    hvp = jax.jit(jax.vmap(lambda u, v, lam, idx: jax.jvp(jax.grad(lambda w: lag(w, lam, idx)), (u,), (v,))[1],
                           in_axes=(None, 0, None, None)))
    evaluate = jax.jit(jax.vmap(lambda u: parts(u)))
    return np.asarray(lb), np.asarray(ub), grad, ratio_jac, hvp, evaluate


def nnls_multipliers(g, J):
    """lam >= 0 minimising |g + J^T lam| (projected gradient on the small active set)."""
    from scipy.optimize import nnls
    if J.shape[0] == 0:
        return np.zeros(0), float(np.linalg.norm(g))
    lam, res = nnls(J.T, -g)
    return lam, float(res)


def probe(problem, x, tol=1e-6, active_ratio=0.97, chunk=8, line_k=6):
    lb, ub, grad, ratio_jac, hvp, evaluate = build(problem)
    n = len(x)
    u = np.clip((np.asarray(x, float) - lb) / (ub - lb), 0.0, 1.0)
    s0, r0, l0, f0 = (np.asarray(a)[0] for a in evaluate(u[None]))
    g = np.asarray(grad(u), float)
    at_lo, at_hi = u < tol, u > 1 - tol
    # KKT sign at the bounds: at the lower bound descent requires g < 0 (moving up helps).
    kkt_bad = (at_lo & (g < 0)) | (at_hi & (g > 0))
    free = ~(at_lo | at_hi)
    active = np.flatnonzero(r0 > active_ratio)
    J = np.asarray(ratio_jac(u), float)[active]
    Jf = J[:, free]
    lam, resid = nnls_multipliers(g[free], Jf)
    # Orthonormal basis of the tangent space {d on free coords : Jf d = 0}.
    if len(active):
        _, sv, vt = np.linalg.svd(Jf, full_matrices=True)
        rank = int(np.sum(sv > 1e-10 * max(sv.max(), 1e-300)))
        Z = vt[rank:].T
    else:
        Z = np.eye(int(free.sum()))
    m = Z.shape[1]
    E = np.zeros((m, n)); E[:, free] = Z.T
    t0 = time.time()
    HZ = np.concatenate([np.asarray(hvp(u, E[i:i + chunk], lam, active), float) for i in range(0, m, chunk)])
    hvp_seconds = time.time() - t0
    Hr = HZ[:, free] @ Z
    Hr = 0.5 * (Hr + Hr.T)
    w, V = np.linalg.eigh(Hr)
    gr = Z.T @ (g[free] + Jf.T @ lam)  # reduced Lagrangian gradient
    scale = max(np.abs(w).max(), 1e-300)
    neg = w < -1e-8 * scale
    # Newton step on the positive part (modified Newton), model decrease.
    wp = np.where(w > 1e-8 * scale, w, np.inf)
    cg = V.T @ gr
    newton_model = float(-0.5 * np.sum(cg ** 2 / wp))
    report = dict(
        n=n, loss=float(l0), sensitivity_loss=float(s0), feasible=bool(f0),
        max_ratio=float(r0.max()), n_active_power=int(len(active)), active_ratios=r0[active].round(5).tolist(),
        multipliers=lam.round(6).tolist(), stationarity_residual=resid,
        grad_norm_free=float(np.linalg.norm(g[free])), reduced_grad_norm=float(np.linalg.norm(gr)),
        n_free=int(free.sum()), n_at_lower=int(at_lo.sum()), n_at_upper=int(at_hi.sum()),
        n_kkt_bad=int(kkt_bad.sum()), kkt_bad_max=float(np.abs(g[kkt_bad]).max()) if kkt_bad.any() else 0.0,
        tangent_dim=m, hvp_seconds=hvp_seconds,
        eig_min=float(w.min()), eig_max=float(w.max()), n_negative=int(neg.sum()),
        eig_low=w[:10].tolist(), eig_quantiles=np.quantile(w, [0, .1, .25, .5, .75, .9, 1]).tolist(),
        newton_model_decrease=newton_model)
    # Coordinate stiffness: diagonal of the projected Hessian Z Hr Z^T per property type.
    names = [q[1] if isinstance(q[0], str) else q[0][1] for q in getattr(problem, 'optimization_pairs', [])]
    diag = np.full(n, np.nan); diag[free] = np.einsum('ij,jk,ik->i', Z, Hr, Z)
    if len(names) == n:
        report['stiffness_by_property'] = {
            p: dict(n_free=int(np.sum(free & (np.array(names) == p))),
                    quantiles=np.nanquantile(np.abs(diag[np.array(names) == p]), [.1, .5, .9]).tolist())
            for p in sorted(set(names)) if np.any(free & (np.array(names) == p))}
    report['_arrays'] = dict(u=u, g=g, free=free, Z=Z, Hr=Hr, eig=w, names=np.array(names))
    # Verify with true evaluations: lines along negative eigenvectors, the Newton
    # direction, and the bound-violating KKT coordinates.
    dirs, names = [], []
    for j in np.argsort(w)[:line_k]:
        d = np.zeros(n); d[free] = Z @ V[:, j]; dirs.append(d); names.append(f'eig{j}:{w[j]:.3g}')
    d = np.zeros(n); d[free] = -Z @ (V @ (cg / np.where(np.isfinite(wp), wp, np.inf)))
    if np.linalg.norm(d) > 0:
        dirs.append(d / np.linalg.norm(d)); names.append(f'newton:|step|={np.linalg.norm(d):.3g}')
    for i in np.flatnonzero(kkt_bad)[:4]:
        d = np.zeros(n); d[i] = 1.0 if at_lo[i] else -1.0; dirs.append(d); names.append(f'kkt{i}')
    steps = np.concatenate([-np.logspace(-6, -0.5, 12), np.logspace(-6, -0.5, 12)])
    lines = []
    for name, d in zip(names, dirs):
        U = np.clip(u[None] + steps[:, None] * d[None], 0.0, 1.0)
        L, F = [], []
        for i in range(0, len(U), chunk):
            _, _, l, f = evaluate(U[i:i + chunk]); L.append(np.asarray(l)); F.append(np.asarray(f))
        L, F = np.concatenate(L), np.concatenate(F)
        Lf = np.where(F & np.isfinite(L), L, np.inf)
        k = int(np.argmin(Lf))
        lines.append(dict(direction=name, best_step=float(steps[k]), best_loss=float(Lf[k]),
                          gain=float(Lf[k] - l0), feasible_fraction=float(F.mean())))
    report['lines'] = lines
    report['best_line_gain'] = min([ln['gain'] for ln in lines], default=0.0)
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('results', type=Path, nargs='+', help='diag result.json files with best_bounded')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--chunk', type=int, default=1, help='vmapped HVPs per call (CPU: 1)')
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    from dfbench.problems import UIFOProblem
    args.out.mkdir(parents=True, exist_ok=True)
    for path in args.results:
        r = json.loads(path.read_text())
        problem = UIFOProblem(size=3, topology_seed=R3_SEEDS[r['case'] - 1][0])
        t0 = time.time()
        rep = probe(problem, np.asarray(r['best_bounded'], float), chunk=args.chunk)
        rep.update(source=str(path), case=r['case'], variant=r['variant'], recorded_loss=r['best_feasible_loss'],
                   seconds=time.time() - t0)
        np.savez_compressed(args.out / f'{path.parent.name}.npz', **rep.pop('_arrays'))
        (args.out / f'{path.parent.name}.json').write_text(json.dumps(rep, indent=1))
        print(json.dumps({k: rep[k] for k in ('case', 'loss', 'n_free', 'tangent_dim', 'n_active_power', 'n_kkt_bad',
                                              'eig_min', 'eig_max', 'n_negative', 'newton_model_decrease',
                                              'best_line_gain', 'seconds')}), flush=True)


if __name__ == '__main__':
    main()

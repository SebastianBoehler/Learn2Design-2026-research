"""Curvature- and boundary-aware second phases on N's best chains (Grok bets 1-3).

All work happens in the Objective's active (N logit) space after start_logging().
Every point is evaluated through the logged ``vmap_value_and_grad_aux``; curvature
comes from Hessian-vector products of ``obj.value_function()`` inside our own JAX
code, the legal curvature route (no full Hessians, no simulator import).

  newton    batched truncated Newton-CG (Steihaug trust region)        bet 1
  linewidth diagonal curvature (Hutchinson HVP probes) sets per-coordinate
            step radii sqrt(2c/|H_ii|): linewidth-scale steps on stiff
            resonances, large steps on flat coordinates                bet 2
  pwall     Adam, every iterate projected onto the power limit by
            rescaling all lasers (optical powers are linear in them)   bet 3
  adam      the same Adam without projection (paired control)
"""
from __future__ import annotations

import numpy as np

from lab.nls.phase import merits

TIGHT = 1e-12


class Chains:
    """Logged batched evaluation plus per-chain best tracking."""

    def __init__(self, obj):
        self.obj, self.evals = obj, 0
        self.best = None

    def eval(self, Z):
        loss, grad, aux = self.obj.vmap_value_and_grad_aux(np.asarray(Z, float))
        self.evals += len(Z)
        f = np.asarray(loss, float)
        m, _ = merits(f, aux)
        g = np.asarray(grad, float)
        g = np.where(np.isfinite(g), g, 0.0)
        f = np.where(np.isfinite(f), f, np.inf)
        self.best = m if self.best is None else np.minimum(self.best, m)
        return f, g, aux


def make_hvp(obj, chunk=8):
    import jax
    import jax.numpy as jnp
    f = obj.value_function(unbounded=True)
    one = jax.jit(jax.vmap(lambda z, v: jax.jvp(jax.grad(f), (z,), (v,))[1]))
    state = dict(chunk=chunk)

    def hvp(Z, V):
        out, i = [], 0
        while i < len(Z):
            c = state['chunk']
            try:
                out.append(np.asarray(one(jnp.asarray(Z[i:i + c]), jnp.asarray(V[i:i + c])), float))
                i += c
            except Exception as error:  # XLA RESOURCE_EXHAUSTED: halve the batch and retry
                if 'RESOURCE_EXHAUSTED' not in repr(error) or c == 1:
                    raise
                state['chunk'] = max(1, c // 2)
        H = np.concatenate(out)
        return np.where(np.isfinite(H), H, 0.0)
    return hvp


def _to_boundary(p, d, radius):
    """tau >= 0 with |p + tau d| = radius, per row."""
    a, b, c = (d * d).sum(1), 2 * (p * d).sum(1), (p * p).sum(1) - radius ** 2
    return (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0.0))) / np.maximum(2 * a, 1e-300)


def steihaug(hvp, Z, g, radius, iters=10, tol=0.1):
    """Batched truncated CG for min g.p + p.Hp/2, |p| <= radius. Returns p and model Hp."""
    p, Hp = np.zeros_like(g), np.zeros_like(g)
    r, d = g.copy(), -g.copy()
    active = np.linalg.norm(g, axis=1) > 0
    gnorm = np.linalg.norm(g, axis=1)
    for _ in range(iters):
        if not active.any():
            break
        Hd = hvp(Z, d)
        dHd = (d * Hd).sum(1)
        rr = (r * r).sum(1)
        alpha = rr / np.where(dHd > 0, dHd, 1.0)
        p_try = p + alpha[:, None] * d
        hit = active & ((dHd <= 0) | (np.linalg.norm(p_try, axis=1) >= radius))
        tau = _to_boundary(p, d, radius)
        step = np.where(hit, tau, np.where(active, alpha, 0.0))
        p = p + step[:, None] * d
        Hp = Hp + step[:, None] * Hd
        r_new = r + np.where(active & ~hit, alpha, 0.0)[:, None] * Hd
        done = hit | (np.linalg.norm(r_new, axis=1) < tol * gnorm)
        beta = (r_new * r_new).sum(1) / np.maximum(rr, 1e-300)
        d = np.where(active[:, None], -r_new + beta[:, None] * d, d)
        r = np.where(active[:, None], r_new, r)
        active = active & ~done
    return p, Hp


def newton(obj, Z, iters=10, radius0=0.1, radius_max=2.0, log=None):
    ch, hvp = Chains(obj), make_hvp(obj)
    f, g, _ = ch.eval(Z)
    radius = np.full(len(Z), radius0)
    accepted = rejected = rounds = 0
    while not obj.budget_exceeded:
        p, Hp = steihaug(hvp, Z, g, radius, iters)
        if obj.budget_exceeded:
            break
        pred = -((g * p).sum(1) + 0.5 * (p * Hp).sum(1))
        f_new, g_new, _ = ch.eval(Z + p)
        rho = (f - f_new) / np.where(pred > 0, pred, np.inf)
        ok = np.isfinite(f_new) & (f_new < f) & (rho > 0.1)
        on_edge = np.linalg.norm(p, axis=1) > 0.99 * radius
        radius = np.where(rho < 0.25, 0.25 * radius, np.where((rho > 0.75) & on_edge, np.minimum(2 * radius, radius_max), radius))
        radius = np.maximum(radius, 1e-8)
        Z = np.where(ok[:, None], Z + p, Z)
        f, g = np.where(ok, f_new, f), np.where(ok[:, None], g_new, g)
        accepted += int(ok.sum()); rejected += int((~ok).sum()); rounds += 1
        if log is not None:
            log(dict(round=rounds, best=float(np.min(ch.best)), radius=float(np.median(radius))))
    return dict(rounds=rounds, accepted=accepted, rejected=rejected, evals=ch.evals,
                final_radius=radius.tolist(), best=ch.best.tolist())


def linewidth(obj, Z, probes=4, refresh=10, c0=1e-3, r_max=0.3, seed=0, log=None):
    rng = np.random.default_rng(seed)
    ch, hvp = Chains(obj), make_hvp(obj)
    f, g, _ = ch.eval(Z)
    D, c = None, np.full(len(Z), c0)
    accepted = rejected = rounds = 0
    while not obj.budget_exceeded:
        if rounds % refresh == 0:  # Hutchinson: diag(H) ~ E[v * Hv], Rademacher v
            est = np.zeros_like(Z)
            for _ in range(probes):
                V = rng.choice([-1.0, 1.0], size=Z.shape)
                est += V * hvp(Z, V) / probes
            D = np.abs(est) if D is None else 0.5 * D + 0.5 * np.abs(est)
            if obj.budget_exceeded:
                break
        radius = np.minimum(r_max, np.sqrt(2 * c[:, None] / np.maximum(D, 1e-300)))
        floor = 1e-6 * np.median(D, axis=1, keepdims=True) + 1e-12
        step = np.clip(-g / (D + floor), -radius, radius)
        f_new, g_new, _ = ch.eval(Z + step)
        ok = np.isfinite(f_new) & (f_new < f)
        c = np.where(ok, np.minimum(1.5 * c, 1e-1), 0.3 * c)
        Z = np.where(ok[:, None], Z + step, Z)
        f, g = np.where(ok, f_new, f), np.where(ok[:, None], g_new, g)
        accepted += int(ok.sum()); rejected += int((~ok).sum()); rounds += 1
        if log is not None and rounds % 10 == 0:
            log(dict(round=rounds, best=float(np.min(ch.best)), c=float(np.median(c))))
    return dict(rounds=rounds, accepted=accepted, rejected=rejected, evals=ch.evals, best=ch.best.tolist())


class Lasers:
    """Exact projection onto max power ratio = 1 - eps by scaling every laser together."""

    def __init__(self, obj, eps=2e-3):
        names = [q[1] if isinstance(q[0], str) else q[0][1] for q in obj.optimization_pairs]
        self.idx = np.array([i for i, n in enumerate(names) if n == 'power'], int)
        self.lb, self.ub = (np.asarray(b, float) for b in obj.bounds)
        self.th, self.eps = obj.power_thresholds, eps

    def ratio(self, aux):
        pv = aux['power_values']
        parts = [np.asarray(pv[k], float).reshape(len(np.asarray(pv[k])), -1) / self.th[k]
                 for k in ('hard', 'soft', 'detector')]
        return np.concatenate(parts, axis=1).max(axis=1)

    def project(self, Z, ratio):
        if not len(self.idx):
            return Z
        Z = Z.copy()
        lo, hi = self.lb[self.idx], self.ub[self.idx]
        x = lo + (hi - lo) / (1 + np.exp(-Z[:, self.idx]))
        s = (1 - self.eps) / np.where(np.isfinite(ratio) & (ratio > 0), ratio, 1.0)
        u = np.clip((np.clip(x * s[:, None], lo, hi) - lo) / (hi - lo), TIGHT, 1 - TIGHT)
        Z[:, self.idx] = np.log(u / (1 - u))
        return Z


def adam(obj, Z, project=False, lr0=0.02, lr1=0.005, horizon=4000, clip=1.0, log=None):
    ch = Chains(obj)
    lasers = Lasers(obj) if project else None
    m, v = np.zeros_like(Z), np.zeros_like(Z)
    step, ratio = 0, None
    while not obj.budget_exceeded:
        f, g, aux = ch.eval(Z)
        if lasers is not None:  # move the evaluated iterate onto the boundary, re-evaluate there
            Z = lasers.project(Z, lasers.ratio(aux))
            if obj.budget_exceeded:
                break
            f, g, aux = ch.eval(Z)
            ratio = lasers.ratio(aux)
        step += 1
        g = g * np.minimum(1.0, clip / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
        m = 0.9 * m + 0.1 * g
        v = 0.99 * v + 0.01 * g * g
        lr = lr0 + (lr1 - lr0) * min(1.0, step / horizon)
        Z = Z - lr * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.99 ** step)) + 1e-8)
        if log is not None and step % 50 == 0:
            log(dict(step=step, best=float(np.min(ch.best))))
    return dict(steps=step, evals=ch.evals, projected=bool(project), best=ch.best.tolist(),
                final_ratio=None if ratio is None else np.asarray(ratio).tolist())


METHODS = dict(newton=newton, linewidth=linewidth,
               pwall=lambda obj, Z, log=None: adam(obj, Z, project=True, log=log),
               adam=lambda obj, Z, log=None: adam(obj, Z, project=False, log=log))

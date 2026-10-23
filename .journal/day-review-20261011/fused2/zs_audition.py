"""Wide audition (Z3/Z1/Z4) and multi-level single-linkage deduplication (Z4), Oct 23.

wide_audition is s2ft_base.run_audition without native protection: every candidate competes for the
rung targets (AUDITION_RUNGS 512/96/32) on its best merit. Candidates start at their screen merits
(best = merit of z0, best_z = z0), so rung 0 can be deduplicated before any Adam step.

MLSL (Rinnooy Kan & Timmer 1987), applied before each rung and once more before admission: drop
candidate i if another alive candidate j with lower best merit lies within the critical RMS distance
r_k in the sigmoid-logit u space (u = sigmoid(best_z)). r_0 = median nearest-neighbour distance of the
initial pool, r_k = r_0 * MLSL_SHRINK^k (k = rung index, admission = len(rungs)). The dedup never
leaves fewer than min_keep alive: the best removed candidates are restored first.
"""
from __future__ import annotations

import numpy as np

from s2ft_base import adam_direction, audition_lr, sanitize_grad, sigmoid

MLSL_SHRINK = 0.5


def pairwise_rms(u) -> np.ndarray:
    u = np.asarray(u, dtype=np.float64)
    sq = np.sum(u * u, axis=1)
    d2 = np.maximum(sq[:, None] + sq[None, :] - 2.0 * u @ u.T, 0.0) / u.shape[1]
    return np.sqrt(d2)


def median_nn(u) -> float:
    if len(u) < 2:
        return 0.0
    d = pairwise_rms(u)
    np.fill_diagonal(d, np.inf)
    return float(np.median(d.min(axis=1)))


def mlsl_keep(u, merits, radius: float, min_keep: int) -> np.ndarray:
    """Boolean keep mask: i survives unless some j with merits[j] < merits[i] is within radius."""
    merits = np.asarray(merits, dtype=np.float64)
    n = len(merits)
    if n == 0 or radius <= 0:
        return np.ones(n, dtype=bool)
    d = pairwise_rms(u)
    m = np.where(np.isfinite(merits), merits, np.inf)
    better = (m[None, :] < m[:, None]) | ((m[None, :] == m[:, None]) & (np.arange(n)[None, :] < np.arange(n)[:, None]))
    keep = ~np.any((d < radius) & better, axis=1)
    if keep.sum() < min(min_keep, n):
        dropped = np.flatnonzero(~keep)
        restore = dropped[np.argsort(m[dropped], kind="stable")][:min(min_keep, n) - int(keep.sum())]
        keep[restore] = True
    return keep


def _dedup(alive, best, best_z, radius, min_keep):
    idx = np.flatnonzero(alive)
    keep = mlsl_keep(sigmoid(best_z[idx]), best[idx], radius, min_keep)
    out = alive.copy()
    out[idx[~keep]] = False
    return out, int((~keep).sum())


def wide_audition(z0, merits0, grad_eval, should_stop, rungs, dedup=None, min_keep=16) -> dict:
    """grad_eval(Z) -> (merits, grads). Returns run_audition's dict plus dedup radii / removals."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best = np.where(np.isfinite(merits0), np.asarray(merits0, dtype=np.float64), np.inf)
    best_z = z.copy()
    alive = np.ones(len(z), dtype=bool)
    r0 = median_nn(sigmoid(z)) if dedup == "mlsl" else 0.0
    radii, removed = [], []
    total, s, completed, sizes = sum(steps for _, steps in rungs), 0, 0, []
    for r, (target, steps) in enumerate(rungs):
        if dedup == "mlsl":
            radii.append(r0 * MLSL_SHRINK ** r)
            alive, n_rm = _dedup(alive, best, best_z, radii[-1], min_keep)
            removed.append(n_rm)
        if r > 0 and alive.sum() > target:
            idx = np.flatnonzero(alive)
            keep = idx[np.argsort(best[idx], kind="stable")[:target]]
            alive = np.zeros_like(alive)
            alive[keep] = True
        sizes.append(int(alive.sum()))
        ran = 0
        for _ in range(steps):
            if should_stop():
                break
            idx = np.flatnonzero(alive)
            merits, grads = grad_eval(z[idx])
            better = merits < best[idx]
            best[idx[better]] = merits[better]
            best_z[idx[better]] = z[idx[better]]
            s += 1
            m[idx], v[idx], step = adam_direction(m[idx], v[idx], sanitize_grad(grads), s)
            z[idx] -= audition_lr(s, total) * step
            ran += 1
        if ran < steps:
            break
        completed += 1
    if dedup == "mlsl" and completed:
        radii.append(r0 * MLSL_SHRINK ** len(rungs))
        alive, n_rm = _dedup(alive, best, best_z, radii[-1], min_keep)
        removed.append(n_rm)
    return dict(best=best, best_z=best_z, alive=alive, completed=completed, steps=s, sizes=sizes,
                dedup_r0=r0, dedup_radii=radii, dedup_removed=removed)

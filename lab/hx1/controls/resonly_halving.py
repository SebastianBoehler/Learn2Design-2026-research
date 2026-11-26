"""HX1 control: HV1's `resonly` arm in the candidate interface: 2048 NC1 power-routing starts (rule-built, no
library) with every tuning written to resonance at the +-360 deg bound, then lib_halving's schedule.
Starts follow nc_sweep.starts('power') in distribution (own RNG stream, not PF1's exact draws)."""
import numpy as np

RUNGS, KEEP, FINAL_K, BLOCK = (100, 300, 1000), 0.25, 16, 500


def rung(ctx, z, steps):
    z = np.array(z, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    for s in range(1, steps + 1):
        merits, grads = ctx.eval_z(z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        m, v, d = ctx.adam(m, v, grads, s)
        z = z - ctx.lr(s, steps) * d
    return best, best_z


def halving(ctx, X):
    z = ctx.to_z(X)
    for steps in RUNGS:
        best, z = rung(ctx, z, steps)
        order = np.argsort(best, kind="stable")
        z = z[order[:max(FINAL_K, int(np.ceil(len(z) * KEEP)))]]
    z = z[:FINAL_K]
    while True:
        best, z = rung(ctx, z, BLOCK)


N0, MARGIN, COUPLER_R = 2048, 0.02, 0.99


def power_starts(ctx, n):
    lb, ub = ctx.lb, ctx.ub
    u = ctx.rng.random((n, ctx.dim))
    lo, hi = MARGIN, 1 - MARGIN
    for i, k in enumerate(ctx.kinds):
        r = ctx.rng.random(n)
        if k == "reflectivity":
            cu = (COUPLER_R - lb[i]) / (ub[i] - lb[i])
            u[:, i] = np.where(r < 0.2, lo, np.where(r < 0.5, cu, hi))
        elif k == "mass":
            u[:, i] = np.where(r < 0.9, hi, lo)
        elif k == "length":
            u[:, i] = np.where(r < 0.8, hi, lo)
        elif k == "power":
            u[:, i] = hi
        elif k == "db":
            u[:, i] = lo
    return lb + (ub - lb) * u


def search(ctx):
    X = power_starts(ctx, N0)
    signs = np.where(ctx.rng.random((N0, int(ctx.tuning_mask.sum()))) < 0.5, 1.0, -1.0)
    halving(ctx, ctx.resonate(X, signs))

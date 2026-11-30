"""i001 xover: BASE (steered-r14) low-fi race, but the extra low-fi polish on the 128 survivors is replaced by
generations of spatial (grid-region) crossover between raced transplants. A child keeps parent A's parameters
and takes parent B's on one side of a random axis-aligned cut through the 5x5 site grid, so it recombines locked,
already target-adapted sub-structures from different donors (a new source of joint structure). Children race
against their parents on the 10-frequency grid; the best 128 go on. Everything else is BASE."""
import re

import numpy as np


def site_coords(keys):
    """(n, 2) integer grid site of each key's first component, -1 where none."""
    out = np.full((len(keys), 2), -1, int)
    for i, k in enumerate(keys):
        m = re.match(r"\W*([a-z]+)(\d)(\d)", str(k))
        if m:
            out[i] = (int(m.group(2)), int(m.group(3)))
    return out


def crossover(pool, nchild, coords, rng):
    """Children from the ranked pool (best first): A from the top half, B from the whole pool, region cut."""
    n = pool.shape[0]
    has = coords[:, 0] >= 0
    kids = np.empty((nchild, pool.shape[1]))
    for j in range(nchild):
        a = int(rng.integers(0, max(1, n // 2)))
        b = int(rng.integers(0, n - 1))
        b = b + 1 if b >= a else b
        axis = int(rng.integers(0, 2))
        cut = int(rng.integers(1, 4))
        side = coords[:, axis] < cut if rng.random() < 0.5 else coords[:, axis] >= cut
        take = has & side
        kid = pool[a].copy()
        kid[take] = pool[b][take]
        kids[j] = kid
    return kids


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    coords = site_coords(ctx.keys)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    n = Z.shape[0]
    if n > 1024:
        idx = ctx.rng.choice(n, 1024, replace=False)
        Z = Z[idx]

    def pad(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0)
        return A
    Z = pad(Z)

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, True, 0.1)
            o = np.argsort(best)[:max(128, pool.shape[0] // 2)]
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # pool is ranked best first; recombination generations until switch time
        gen = 0
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            try:
                kids = crossover(pool, pool.shape[0], coords, ctx.rng)
            except Exception as e:  # noqa: BLE001  fall back to BASE's extra low-fi steps
                ctx.log("xover failed", repr(e))
                z, best = race(pool, 40, FID, True, 0.06)
                pool = z
                continue
            both = np.concatenate([pool, kids], 0)
            z, best = race(both, 30, FID, True, 0.06)
            o = np.argsort(best)[:pool.shape[0]]
            gen += 1
            ctx.log("xgen", gen, "kids kept", int(np.sum(o >= pool.shape[0])), "of", pool.shape[0],
                    "best", float(best[o[0]]), "best kid", float(np.min(best[pool.shape[0]:])),
                    "top8 kids", int(np.sum(o[:8] >= pool.shape[0])))
            pool = z[o]
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    # full fidelity: re-rank, then 64 survivors (BASE)
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:64]
    pool = pool[o]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

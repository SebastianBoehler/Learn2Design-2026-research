"""R3 ffhead2: early full-fidelity depth without cutting BASE's race: ff audition + descent of 64 rows, then BASE's
low-fi race on ALL 1024 starts (the 64 descended rows swapped in for their originals), then BASE unchanged.

R2 ffhand (b020) and ffhead (b021) both let a 6-step full-fidelity audition cut 1024 -> 256 before the low-fi race;
both lost at 1200 s through valley changes to shallower basins (5/13 each: 0 and 1 deeper). ffhead still had 300-s
depth (d -0.05, 8/10). Here nothing is cut before the race:
  1. ff audition: AUD_STEPS full-fidelity steps (tunings frozen) on BASE's random 1024 (scored from second ~5);
  2. ff descent of the best 64 (BASE's descent rule) until HEAD_FRAC of the global phase (early depth);
  3. the 64 descended rows replace their originals in the 1024 and BASE's race, re-rank and descent run unchanged.
The race keeps its 50-step low-fi rungs over all 1024 starts (fewer seconds, since the head took HEAD_FRAC).
Basin-selection mechanism tested: whether early-depth insurance can coexist with BASE's breadth-first basin choice;
judged at 300 s (early depth) and 1200 s (valley changes vs BASE).
"""
import numpy as np

AUD_STEPS, HEAD_FRAC = 4, 0.25
def ff_head(ctx, Z, tm):
    """Audition all rows at full fidelity, descend the best 64 until HEAD_FRAC of the phase; return Z with them in."""
    def ev(z):
        f, g = ctx.eval_z(z)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))
    z, m, v = Z.copy(), np.zeros_like(Z), np.zeros_like(Z)
    best = np.full(Z.shape[0], np.inf)
    for s in range(1, AUD_STEPS + 1):
        f, g = ev(z)
        best = np.minimum(best, f)
        g = g.copy(); g[:, tm] = 0.0
        m, v, d = ctx.adam(m, v, g, s)
        z = np.clip(z - 0.1 * d, -14, 14)
    top = np.argsort(best)[:64]
    head = z[top]
    m, v = np.zeros_like(head), np.zeros_like(head)
    t0, t_end, s = ctx.elapsed(), HEAD_FRAC * ctx.budget, 0
    while ctx.elapsed() < t_end:
        s += 1
        f, g = ev(head)
        lr = 0.12 * (1 - min((ctx.elapsed() - t0) / max(t_end - t0, 1.0), 1.0)) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        head = np.clip(head - step, -14, 14)
    ctx.log("ff head: audition best", float(best.min()), "descent steps", s)
    Z = Z.copy()
    Z[top] = head
    return Z


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    # order by donor loss is unknown here; keep all, cap at 1024 by random subset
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
    Z = ff_head(ctx, Z, np.asarray(ctx.tuning_mask, bool))

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr, m=None, v=None):
        if m is None:
            m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best, bz, m, v

    def top(z, score, k):
        o = np.argsort(score)[:k]
        return o

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        t0 = ctx.elapsed()
        # first call builds the low-fidelity engine
        ev(Z[:64], FID)
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)
            k = max(128, pool.shape[0] // 2)
            o = top(z, best, k)
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # extra low-fi steps on the 128 survivors until switch time
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
        pool = pad(pool)
    else:
        pool = Z[:256]
        pool = pad(pool)

    # full fidelity: re-rank, then 64 survivors
    f, _ = ev(pool, 50)
    o = top(pool, f, 64)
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

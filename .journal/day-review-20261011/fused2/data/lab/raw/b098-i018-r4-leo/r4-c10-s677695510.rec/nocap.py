"""R1 nocap: global40 racing that auditions every start instead of a random 1024.

BASE subsamples the ~1,870 starts (lib-v5 transplants outside the orbit + 256 fresh resonant) to a random 1024 before
the first rung, so ~45 % of donors are never auditioned. INIT1: donor priors do not predict fit, a short audition does,
and an oracle 16 donors are worth ~0.12 at 4 h. Here the first rung races all starts at low fidelity (a cheaper first
rung of 25 steps so the first cut costs about what BASE's 50-step rung over 1024 costs), then BASE continues unchanged.
"""
import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    # order by donor loss is unknown here; keep all, cap at 1024 by random subset
    first = True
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
            z, best, bz, m, v = race(pool, 25 if first else 50, FID, True, 0.1)
            k = max(128, min(512, pool.shape[0] // 2)) if first else max(128, pool.shape[0] // 2)
            first = False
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

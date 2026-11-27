import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    n = Z.shape[0]
    if n > 1536:
        Z = Z[ctx.rng.choice(n, 1536, replace=False)]

    def pad(A, *more):
        r = (-A.shape[0]) % 64
        if r:
            ix = ctx.rng.integers(0, A.shape[0], r)
            A = np.concatenate([A, A[ix]], 0)
            more = tuple(np.concatenate([B, B[ix]], 0) for B in more)
        return (A,) + more if more else A

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, lr, m, v, tscale):
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            g = g.copy()
            if tscale == 0.0:
                g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if tscale != 0.0:
                step = step.copy(); step[:, tm] *= tscale
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best, bz, m, v

    FID = 10
    pool = pad(Z)
    if ctx.remaining() > 330:
        ev(pool[:64], FID)  # builds low-fi engine
        t_switch = ctx.elapsed() + 0.45 * ctx.remaining()
        m = np.zeros_like(pool); v = np.zeros_like(pool)
        while pool.shape[0] > 192 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 40, FID, 0.1, m, v, 0.0)
            k = max(192, (pool.shape[0] // 2) // 64 * 64)
            o = np.argsort(best)[:k]
            pool, m, v = bz[o], m[o], v[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15:
            z, best, bz, m, v = race(pool, 30, FID, 0.05, m, v, 0.0)
            pool = bz
            m = np.zeros_like(pool); v = np.zeros_like(pool)
    else:
        pool = pad(Z[:384])

    # full-fidelity re-rank
    pool = pad(pool)
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:128]
    pool = pool[o]
    pool = pad(pool)
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    best = np.full(pool.shape[0], np.inf)
    bz = pool.copy()
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    halved = False
    while True:
        s += 1
        f, g = ev(pool, 50)
        imp = f < best
        best = np.where(imp, f, best)
        bz[imp] = pool[imp]
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        if not halved and (s >= 60 or frac > 0.25):
            o = np.argsort(best)[:64]
            pool, bz, best, m, v = pool[o], bz[o], best[o], m[o], v[o]
            halved = True
            continue
        # revert diverged rows
        bad = f > best + 0.5
        if bad.any():
            pool[bad] = bz[bad]
            m[bad] = 0.0; v[bad] = 0.0
            g = g.copy(); g[bad] = 0.0
        lr = 0.10 * (1 - frac) + 0.012
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.1
        pool = np.clip(pool - step, -14, 14)

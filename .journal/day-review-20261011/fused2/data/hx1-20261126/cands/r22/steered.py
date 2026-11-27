import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    n = Z.shape[0]
    if n > 2048:
        Z = Z[ctx.rng.choice(n, 2048, replace=False)]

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

    def race(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
        return bz, best

    FID = 10
    pool = Z
    if ctx.remaining() > 330:
        ev(Z[:64], FID)  # builds low-fi engine
        t_switch = ctx.elapsed() + 0.45 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            bz, best = race(pool, 50, FID, 0.1)
            k = max(128, pool.shape[0] // 2)
            k = (k // 64) * 64
            pool = bz[np.argsort(best)[:k]]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 20 and pool.shape[0] >= 64:
            bz, best = race(pool, 40, FID, 0.06)
            pool = bz
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    best = np.full(pool.shape[0], np.inf)
    bz = pool.copy()
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    unfrozen = False
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        imp = f < best
        best = np.where(imp, f, best)
        bz[imp] = pool[imp]
        late = frac > 0.7
        if late and not unfrozen:
            unfrozen = True
            pool = bz.copy()
            m = np.zeros_like(pool); v = np.zeros_like(pool)
            s = 1
            f, g = ev(pool, 50)
        if late:
            bad = f > best + 0.02
            if bad.any():
                pool[bad] = bz[bad]
                m[bad] = 0.0; v[bad] = 0.0
        lr = 0.12 * (1 - frac) + 0.015
        g = g.copy()
        if not late:
            g[:, tm] = 0.0
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        if late:
            step[:, tm] *= 0.005
        pool = np.clip(pool - step, -14, 14)

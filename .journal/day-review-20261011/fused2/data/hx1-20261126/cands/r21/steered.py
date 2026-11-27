import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    # drop duplicate rows
    _, ui = np.unique(np.round(Z, 4), axis=0, return_index=True)
    Z = Z[np.sort(ui)]
    n = Z.shape[0]
    if n > 1024:
        Z = Z[ctx.rng.choice(n, 1024, replace=False)]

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

    def race(z, steps, fid, freeze, lr, deadline):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            g = g.copy()
            if freeze:
                g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.elapsed() > deadline or ctx.remaining() < 2:
                break
        return z, best, bz

    FID = 10
    pool = None
    if ctx.remaining() > 330:
        ev(Z[:64], FID)  # builds low-fi engine
    if ctx.remaining() > 300:
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best, bz = race(pool, 50, FID, True, 0.1, t_switch)
            k = max(128, pool.shape[0] // 2)
            o = np.argsort(best)[:k]
            pool = bz[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz = race(pool, 40, FID, True, 0.06, t_switch)
            pool = bz
        pool = pad(pool[:128])
    else:
        pool = pad(Z[:128])

    # full-fidelity re-rank, keep 128 -> short race -> cull to 64
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:128]
    pool = pad(pool[o])
    tend = ctx.elapsed() + ctx.remaining()
    t_cull = ctx.elapsed() + 0.25 * ctx.remaining()
    z, best, bz = race(pool, 30, 50, False, 0.10, t_cull)
    o = np.argsort(best)[:64]
    pool = bz[o]

    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(tend - tstart, 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.10 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

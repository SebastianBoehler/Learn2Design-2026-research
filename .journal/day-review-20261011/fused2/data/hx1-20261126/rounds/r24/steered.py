import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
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

    def race(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    FID = 10
    FLOOR = 256
    if ctx.remaining() > 330:
        ev(Z[:64], FID)  # builds low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > FLOOR and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, 0.1)
            k = max(FLOOR, pool.shape[0] // 2)
            pool = z[np.argsort(best)[:k]]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best = race(pool, 30, FID, 0.06)
            pool = z
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    # full-fidelity handover: re-rank, refine 128, then keep 64
    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:128]]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    for s in range(1, 41):
        f, g = ev(pool, 50)
        m, v, d = ctx.adam(m, v, g, s)
        step = 0.1 * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)
    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]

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

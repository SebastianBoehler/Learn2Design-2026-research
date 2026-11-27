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
        try:
            lib = ctx.library
            if len(lib) == n:
                L = np.array([float(e["loss"]) for e in lib])
                L = np.nan_to_num(L, nan=1e3)
                order = np.argsort(L)
                top_idx = order[:768]
                rest = order[768:]
                extra = ctx.rng.choice(rest, 1024 - 768, replace=False)
                idx = np.concatenate([top_idx, extra])
            else:
                idx = ctx.rng.choice(n, 1024, replace=False)
        except Exception:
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

    def race(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
        return z, best

    FID = 10
    use_low = ctx.remaining() > 330
    if use_low:
        ev(Z[:64], FID)
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, 0.1)
            k = max(128, pool.shape[0] // 2)
            pool = z[np.argsort(best)[:k]]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _ = race(pool, 40, FID, 0.06)
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    bz = pool.copy(); bf = np.full(64, np.inf)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    cloned = False
    while True:
        s += 1
        f, g = ev(pool, 50)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = pool[imp]
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        if s % 25 == 0:
            bad = f > bf + 0.3
            if bad.any():
                pool[bad] = bz[bad]
                m[bad] = 0.0; v[bad] = 0.0
                f, g = ev(pool, 50)
        if not cloned and frac > 0.5:
            cloned = True
            o = np.argsort(bf)
            w, b = o[-12:], o[:12]
            pool[w] = bz[b]
            noise = 0.05 * ctx.rng.standard_normal((12, pool.shape[1]))
            noise[:, tm] = 0.0
            pool[w] = np.clip(pool[w] + noise, -14, 14)
            m[w] = 0.0; v[w] = 0.0
            f, g = ev(pool, 50)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

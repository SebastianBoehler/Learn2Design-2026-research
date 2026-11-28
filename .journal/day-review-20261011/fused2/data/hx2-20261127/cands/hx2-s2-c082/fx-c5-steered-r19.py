import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))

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

    def race(z, steps, fid, lr, deadline):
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
            if ctx.elapsed() > deadline or ctx.remaining() < 2:
                break
        return z, best, bz

    FID = 10
    use_low = ctx.remaining() > 330
    if use_low:
        ev(Z[:64], FID)  # builds low-fidelity engine
        t_switch = ctx.elapsed() + 0.45 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 256 and ctx.elapsed() < t_switch:
            z, best, bz = race(pool, 50, FID, 0.1, t_switch)
            k = max(256, ((pool.shape[0] // 2 + 63) // 64) * 64)
            o = np.argsort(best)[:k]
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        bzs = pool.copy()
        while ctx.elapsed() < t_switch - 20:
            z, best, bz = race(pool, 30, FID, 0.06, t_switch)
            pool = z
            bzs = bz
        cand = np.concatenate([pad(pool), pad(bzs)], 0)
    else:
        cand = pad(Z[:256])

    f, _ = ev(cand, 50)
    o = np.argsort(f)[:64]
    pool = cand[o]
    ctx.log("full rerank", float(f[o[0]]))
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    refresh = [0.4, 0.7]
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        if refresh and frac >= refresh[0]:
            refresh.pop(0)
            o = np.argsort(f)
            good = o[:32]; bad = o[32:]
            pool = pool.copy(); m = m.copy(); v = v.copy()
            pool[bad] = pool[good]
            m[bad] = m[good]; v[bad] = v[good]
            noise = ctx.rng.normal(0.0, 0.05, size=(bad.size, pool.shape[1]))
            noise[:, tm] = 0.0
            pool[bad] = np.clip(pool[bad] + noise, -14, 14)
            g = g.copy(); g[bad] = g[good]
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

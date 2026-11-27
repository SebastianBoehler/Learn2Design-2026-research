import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    n = Z.shape[0]
    CAP = 1024
    if n > CAP:
        sel = None
        try:
            lib = ctx.library
            if len(lib) == n:
                ls = np.array([float(e["loss"]) for e in lib])
                order = np.argsort(ls)
                head = order[:CAP // 2]
                rest = order[CAP // 2:]
                tail = ctx.rng.choice(rest, CAP - CAP // 2, replace=False)
                sel = np.concatenate([head, tail])
        except Exception:
            sel = None
        if sel is None:
            sel = ctx.rng.choice(n, CAP, replace=False)
        Z = Z[sel]
    # drop duplicate starts
    try:
        _, idx = np.unique(np.round(Z, 4), axis=0, return_index=True)
        Z = Z[np.sort(idx)]
    except Exception:
        pass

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
            if ctx.remaining() < 2:
                break
        return z, best, bz

    def pick(zs, f, k):
        o = np.argsort(f)
        keep = []; defer = []
        zn = zs[:, ~tm] if (~tm).any() else zs
        tol = 2e-3 * np.sqrt(zn.shape[1])
        for i in o:
            if len(keep) >= k:
                break
            ok = True
            for j in keep:
                if np.linalg.norm(zn[i] - zn[j]) < tol:
                    ok = False
                    break
            (keep if ok else defer).append(i)
        for i in defer:
            if len(keep) >= k:
                break
            keep.append(i)
        return np.array(keep[:k])

    pool = Z
    if ctx.remaining() > 330:
        FID = 10
        ev(Z[:64], FID)  # builds low-fi engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best, bz = race(pool, 50, FID, 0.1)
            k = max(128, pool.shape[0] // 2)
            o = np.argsort(best)[:k]
            pool = bz[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz = race(pool, 40, FID, 0.06)
            pool = bz
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    f, _ = ev(pool, 50)
    o = pick(pool, f, 64)
    pool = pool[o]
    nrow = pool.shape[0]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    bestf = np.full(nrow, np.inf)
    bz = pool.copy()
    bad = np.zeros(nrow, int)
    rs = np.ones(nrow)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    nt = ~tm
    while True:
        s += 1
        f, g = ev(pool, 50)
        imp = f < bestf - 1e-9
        bestf = np.where(imp, f, bestf)
        bz[imp] = pool[imp]
        bad = np.where(imp, 0, bad + 1)
        rs = np.where(imp, np.minimum(1.0, rs * 1.05), rs)
        # rollback rows that drifted away from their best point
        rb = bad >= 8
        if rb.any():
            pool[rb] = bz[rb]
            m[rb] = 0.0; v[rb] = 0.0
            rs[rb] = np.maximum(0.1, rs[rb] * 0.5)
            bad[rb] = 0
            f, g = f.copy(), g.copy()
            g[rb] = 0.0
        # recycle worst rows as noisy copies of best rows (non-tuning coordinates only)
        if s % 40 == 0:
            o = np.argsort(bestf)
            nk = 8
            for a, b in zip(o[-nk:], o[:nk]):
                pool[a] = bz[b]
                noise = ctx.rng.normal(0.0, 0.03, pool.shape[1])
                noise[tm] = 0.0
                pool[a] = np.clip(pool[a] + noise, -14, 14)
                bz[a] = pool[a]; bestf[a] = np.inf
                m[a] = 0.0; v[a] = 0.0; rs[a] = 1.0; bad[a] = 0
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = (lr * rs)[:, None] * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

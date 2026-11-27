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

    # full-fidelity handoff: 128 diverse survivors, short race, then halve to 64
    f, _ = ev(pool, 50)
    k0 = min(128, (pool.shape[0] // 64) * 64)
    o = pick(pool, f, k0)
    pool = pool[o]
    if pool.shape[0] >= 128 and ctx.remaining() > 60:
        z, best, bz = race(pool, 25, 50, 0.08)
        o = pick(bz, best, 64)
        pool = bz[o]
    else:
        pool = pool[:64]
        if pool.shape[0] < 64:
            pool = pad(pool)

    m = np.zeros_like(pool); v = np.zeros_like(pool)
    best = np.full(pool.shape[0], np.inf)
    bz = pool.copy()
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        imp = f < best
        best = np.where(imp, f, best)
        bz[imp] = pool[imp]
        if s % 15 == 0:
            bad = f > best + 0.03
            if bad.any():
                pool[bad] = bz[bad]
                m[bad] = 0.0; v[bad] = 0.0
                f2 = None
                continue
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

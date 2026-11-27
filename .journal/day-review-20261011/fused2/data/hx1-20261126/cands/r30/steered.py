import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng

    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    n = Z.shape[0]

    # donor mix: deepest half plus random half of the remainder
    cap = 1024
    if n > cap:
        sel = None
        lib = ctx.library
        if len(lib) == n:
            losses = np.array([float(e["loss"]) for e in lib])
            order = np.argsort(losses)
            head = order[:cap // 2]
            rest = order[cap // 2:]
            tail = rng.choice(rest, cap - cap // 2, replace=False)
            sel = np.concatenate([head, tail])
        if sel is None:
            sel = rng.choice(n, cap, replace=False)
        Z = Z[sel]

    def pad(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[rng.integers(0, A.shape[0], r)]], 0)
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
        m = np.zeros_like(z)
        v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            g = g.copy()
            g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return best, bz

    def pick(zs, f, k):
        order = np.argsort(f)
        free = zs[:, ~tm] if (~tm).any() else zs
        tol = 2e-3 * np.sqrt(free.shape[1])
        keep, defer = [], []
        for i in order:
            if len(keep) >= k:
                break
            if all(np.linalg.norm(free[i] - free[j]) >= tol for j in keep):
                keep.append(i)
            else:
                defer.append(i)
        for i in defer:
            if len(keep) >= k:
                break
            keep.append(i)
        return np.array(keep[:k])

    fid = 10
    pool = Z
    if ctx.remaining() > 360:
        ev(Z[:64], fid)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.45 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            best, bz = race(pool, 50, fid, 0.1)
            k = max(128, pool.shape[0] // 2)
            keep = np.argsort(best)[:k]
            pool = bz[keep]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            best, bz = race(pool, 40, fid, 0.06)
            pool = bz
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    f, _ = ev(pool, 50)
    pool = pool[pick(pool, f, 64)]

    m = np.zeros_like(pool)
    v = np.zeros_like(pool)
    t0 = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - t0) / dur, 1.0)
        lr = 0.12 * (1.0 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

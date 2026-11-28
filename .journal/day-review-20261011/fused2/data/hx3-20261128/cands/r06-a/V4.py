import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    ts = ctx.elapsed()
    T = float(ctx.budget)

    def clean(f, g):
        f = np.asarray(f, dtype=float).copy()
        g = np.asarray(g, dtype=float).copy()
        f[~np.isfinite(f)] = 1e9
        g[~np.isfinite(g)] = 0.0
        return f, g

    def eval_chunks(Z, chunk=256):
        n = len(Z)
        out = np.empty(n)
        for i in range(0, n, chunk):
            zz = Z[i:i + chunk]
            k = len(zz)
            padn = (-k) % 64
            if padn:
                zz = np.concatenate([zz, zz[rng.integers(0, k, padn)]], 0)
            f, g = ctx.eval_z(zz)
            f, g = clean(f, g)
            out[i:i + k] = f[:k]
        return out

    # ---- candidate pool: transplants and resonant twins
    try:
        X = np.asarray(ctx.transplant_all(), dtype=float)
    except Exception:
        X = np.zeros((0, dim))
    if X.ndim != 2 or len(X) == 0:
        Zc = rng.normal(0, 1.0, (256, dim))
    else:
        Xr = np.asarray(ctx.resonate(X), dtype=float)
        Zc = np.clip(np.concatenate([np.asarray(ctx.to_z(X)), np.asarray(ctx.to_z(Xr))], 0), -6, 6)
    Zc = np.nan_to_num(Zc, nan=0.0, posinf=6.0, neginf=-6.0)
    mc = eval_chunks(Zc)
    order = np.argsort(mc)
    P = 256
    sel = order[:P]
    z = Zc[sel].copy()
    bm = mc[sel].copy()
    if len(z) < P:
        k = P - len(z)
        base = z[rng.integers(0, len(z), k)]
        z = np.concatenate([z, base + 0.3 * rng.normal(size=base.shape)], 0)
        bm = np.concatenate([bm, np.full(k, np.inf)])
    z = np.clip(z, -8, 8)
    bz = z.copy()
    age = np.zeros(len(z), dtype=int)
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    pulled = False
    last_log = 0.0

    def target_size(u):
        if u < 0.10:
            return 256
        if u < 0.30:
            return 128
        return 64

    while True:
        now = ctx.elapsed()
        u = min(max((now - ts) / max(T - ts, 1.0), 0.0), 1.0)

        # successive halving by best-so-far merit
        tgt = target_size(u)
        if len(z) > tgt:
            keep = np.argsort(bm)[:tgt]
            z, bz, bm, age, m, v = z[keep], bz[keep], bm[keep], age[keep], m[keep], v[keep]

        # final pull-back to per-row bests
        if u > 0.92 and not pulled:
            pulled = True
            z = bz.copy()
            m[:] = 0
            v[:] = 0

        f, g = ctx.eval_z(z)
        f, g = clean(f, g)
        s += 1

        imp = f < bm
        bz[imp] = z[imp]
        bm[imp] = f[imp]
        age = np.where(imp, 0, age + 1)

        m, v, d = ctx.adam(m, v, g, s)
        if u < 0.85:
            lr = 0.2 + (0.02 - 0.2) * (u / 0.85)
        else:
            lr = 0.02 + (0.005 - 0.02) * ((u - 0.85) / 0.15)
        z = np.clip(z - lr * d, -8, 8)

        # respawn stalled / infeasible rows by elite crossover
        if u < 0.85 and len(z) >= 16:
            stall = (age > 40) | ((f >= 500) & (age > 10))
            idx = np.where(stall)[0]
            if len(idx) > 0:
                elite = np.argsort(bm)[:8]
                for i in idx:
                    a, b = rng.choice(elite, 2, replace=True)
                    mask = rng.random(dim) < 0.5
                    child = np.where(mask, bz[a], bz[b]) + 0.05 * rng.normal(size=dim)
                    z[i] = np.clip(child, -8, 8)
                    bz[i] = z[i]
                    bm[i] = np.inf
                    m[i] = 0
                    v[i] = 0
                    age[i] = 0

        if now - last_log > 60:
            last_log = now
            fin = bm[np.isfinite(bm)]
            ctx.log("step", s, "u", round(u, 3), "rows", len(z),
                    "best", float(fin.min()) if len(fin) else None, "lr", round(lr, 4))

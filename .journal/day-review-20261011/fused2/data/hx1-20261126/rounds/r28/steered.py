import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    free = (~np.asarray(ctx.tuning_mask, dtype=bool)).astype(float)
    ZC = 8.0

    def pad(Z):
        n = Z.shape[0]
        r = (-n) % 64
        if r:
            Z = np.concatenate([Z, Z[rng.integers(0, n, r)]], 0)
        return Z

    def clipz(Z):
        return np.clip(Z, -ZC, ZC)

    def ev(Z):
        f, g = ctx.eval_z(Z)
        f = np.asarray(f, dtype=float)
        f = np.where(np.isfinite(f), f, 1e6)
        g = np.nan_to_num(np.asarray(g, dtype=float))
        return f, g

    def adam_run(Z, steps, lr_fn):
        Z = clipz(pad(Z))
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        bestf = np.full(Z.shape[0], np.inf)
        bestZ = Z.copy()
        for s in range(1, steps + 1):
            f, g = ev(Z)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestZ[imp] = Z[imp]
            if ctx.remaining() < 2:
                break
            m, v, d = ctx.adam(m, v, g * free, s)
            Z = clipz(Z - lr_fn(s, steps) * d * free)
        f, _ = ev(Z)
        imp = f < bestf
        bestf = np.where(imp, f, bestf)
        bestZ[imp] = Z[imp]
        return bestZ, bestf

    # Stage 1: zero-step full-fidelity ranking of all transplants
    X = np.asarray(ctx.transplant_all(), dtype=float)
    Z0 = clipz(ctx.to_z(X))
    Z0 = pad(Z0)
    f0 = []
    for i in range(0, Z0.shape[0], 64):
        f, _ = ev(Z0[i:i + 64])
        f0.append(f)
    f0 = np.concatenate(f0)
    order = np.argsort(f0)
    top = Z0[order[:128]]

    # Stage 2: lock-frozen Adam on the top 128
    pool_Z, pool_f = adam_run(top, 200, ctx.lr)
    o = np.argsort(pool_f)[:64]
    pool_Z, pool_f = pool_Z[o], pool_f[o]
    ctx.log("stage2 best", float(pool_f[0]))

    # Stage 3: segment recombination among elites + short Adam bursts
    while ctx.remaining() > 5:
        n = pool_Z.shape[0]
        C = np.empty((128, dim))
        for k in range(128):
            a, b = rng.choice(n, 2, replace=False)
            # bias towards better parents
            if rng.random() < 0.5:
                a = int(rng.integers(0, max(2, n // 4)))
            t = rng.uniform(-0.3, 1.3)
            zc = pool_Z[a].copy()
            fm = free > 0
            zc[fm] = pool_Z[a][fm] + t * (pool_Z[b][fm] - pool_Z[a][fm])
            C[k] = zc
        cZ, cf = adam_run(C, 25, lambda s, tot: 0.06)
        allZ = np.concatenate([pool_Z, cZ], 0)
        allf = np.concatenate([pool_f, cf], 0)
        o = np.argsort(allf)[:64]
        pool_Z, pool_f = allZ[o], allf[o]
        ctx.log("elite best", float(pool_f[0]), "t", float(ctx.elapsed()))

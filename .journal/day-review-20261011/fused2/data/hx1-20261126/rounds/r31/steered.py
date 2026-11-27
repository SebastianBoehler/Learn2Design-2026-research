import numpy as np


def search(ctx):
    B = 128
    free = ~np.asarray(ctx.tuning_mask, dtype=bool)
    fmask = free.astype(float)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    rng = ctx.rng
    rg = ub - lb

    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb + 1e-6 * rg, ub - 1e-6 * rg)
    n = X0.shape[0]
    npad = (-n) % 64
    if npad:
        X0 = np.vstack([X0, X0[rng.integers(0, n, npad)]])
    Z0 = ctx.to_z(X0)

    # one-shot gradient-aware ranking
    score = np.full(Z0.shape[0], np.inf)
    for i in range(0, Z0.shape[0], 64):
        f, g = ctx.eval_z(Z0[i:i + 64])
        f = np.asarray(f)
        g = np.asarray(g)
        pred = 0.1 * np.sum(np.abs(g) * fmask, axis=1)
        s = f - 0.5 * pred
        s[f >= 500] = np.inf
        score[i:i + 64] = s
    order = np.argsort(score)
    idx = order[:B]
    if len(idx) < B:
        idx = np.concatenate([idx, rng.choice(order[:max(1, len(order))], B - len(idx))])
    Z = Z0[idx].copy()
    bestZ = Z.copy()
    bestF = np.full(B, np.inf)

    def record(f, z):
        f = np.asarray(f)
        ok = (f < bestF) & (f < 500)
        bestF[ok] = f[ok]
        bestZ[ok] = z[ok]

    cyc = 0
    L = 120
    while True:
        cyc += 1
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        for s in range(1, L + 1):
            f, g = ctx.eval_z(Z)
            g = np.asarray(g) * fmask
            record(f, Z)
            m, v, d = ctx.adam(m, v, g, s)
            lr = 0.01 + 0.14 * 0.5 * (1 + np.cos(np.pi * s / L))
            Z = Z - lr * np.asarray(d) * fmask
            Z = np.clip(Z, -12, 12)
        f, g = ctx.eval_z(Z)
        record(f, Z)

        # bound snapping, accepted only on improvement
        X = np.asarray(ctx.to_x(bestZ), float)
        Xs = X.copy()
        near_lo = (X - lb) < 0.03 * rg
        near_hi = (ub - X) < 0.03 * rg
        Xs = np.where(near_lo & free, lb + 1e-6 * rg, Xs)
        Xs = np.where(near_hi & free, ub - 1e-6 * rg, Xs)
        Zs = ctx.to_z(Xs)
        f, g = ctx.eval_z(Zs)
        record(f, Zs)

        # cull and clone
        o = np.argsort(bestF)
        half = B // 2
        top = o[:half // 2]
        bad = o[half:]
        src = rng.choice(top, len(bad))
        noise = rng.normal(0, 0.05, (len(bad), Z.shape[1])) * fmask
        bestZ[bad] = bestZ[src] + noise
        bestF[bad] = np.inf
        Z = bestZ.copy()
        # rows with no feasible record keep their start
        ctx.log("cycle", cyc, "best", float(np.min(bestF)), "elapsed", ctx.elapsed())

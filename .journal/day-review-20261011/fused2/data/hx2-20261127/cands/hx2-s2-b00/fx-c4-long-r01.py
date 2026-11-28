import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    B = float(ctx.budget)

    def ev(z):
        n = z.shape[0]
        p = (-n) % 64
        zz = np.vstack([z, np.repeat(z[-1:], p, axis=0)]) if p else z
        f, g = ctx.eval_z(zz)
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f[:n], g[:n]

    def tz(X):
        eps = 1e-6 * (ub - lb)
        return np.asarray(ctx.to_z(np.clip(X, lb + eps, ub - eps)), float)

    X = np.asarray(ctx.transplant_all(), float)
    if X.ndim != 2 or len(X) == 0:
        X = np.asarray(ctx.resonate(np.tile((lb + ub) / 2, (64, 1))), float)
    S = X.copy()
    S[:, tm] = np.clip(np.round(S[:, tm] / 180.0) * 180.0, lb[tm], ub[tm])
    R = np.asarray(ctx.resonate(X), float)
    C = np.vstack([X, S, R])

    # screen
    fs = []
    for i in range(0, len(C), 64):
        if ctx.elapsed() > 0.3 * B:
            break
        zc = tz(C[i:i + 64])
        f, _ = ev(zc)
        fs.append(f)
    fs = np.concatenate(fs)
    C = C[:len(fs)]
    order = np.argsort(fs)[:128]
    Z = tz(C[order])
    if len(Z) < 64:
        extra = Z[np.random.default_rng(0).integers(0, len(Z), 64 - len(Z))]
        Z = np.vstack([Z, extra])
    n = len(Z)
    zt = Z[:, tm].copy()
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    bz = Z.copy()
    bf = np.full(n, np.inf)
    s = 0
    phaseA_end = 0.55 * B
    # phase A: tunings frozen
    while ctx.elapsed() < phaseA_end:
        s += 1
        f, g = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        g[:, tm] = 0.0
        m, v, d = ctx.adam(m, v, g, s)
        Z = Z - ctx.lr(min(s, 300), 300) * d
        Z[:, tm] = zt
        # revert badly diverged rows
        bad = f > bf + 0.3
        if bad.any():
            Z[bad] = bz[bad]
            m[bad] = 0.0
            v[bad] = 0.0
    # select best 64
    keep = np.argsort(bf)[:64]
    Z = bz[keep].copy()
    bz = Z.copy()
    bf = bf[keep].copy()
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    s = 0
    # phase B: thaw tunings at small step, revert to best
    while True:
        s += 1
        f, g = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        m, v, d = ctx.adam(m, v, g, s)
        d[:, tm] *= 0.1
        Z = Z - ctx.lr(min(s, 600), 600) * d
        bad = f > bf + 0.05
        if bad.any():
            Z[bad] = bz[bad]
            m[bad] = 0.0
            v[bad] = 0.0
            s = max(s, 1)

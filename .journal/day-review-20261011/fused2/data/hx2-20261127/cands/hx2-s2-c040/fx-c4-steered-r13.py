import numpy as np

ZC = 9.0
M = 8


def search(ctx):
    dim = ctx.dim
    X0 = np.asarray(ctx.transplant_all(), dtype=float)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    X0 = np.clip(X0, lb, ub)
    tm = np.asarray(ctx.tuning_mask, bool)

    def frozen(X):
        r = np.abs(((X + 90.0) % 180.0) - 90.0)
        return tm[None, :] & (r < 0.05)

    def zof(X):
        u = (X - lb) / np.maximum(ub - lb, 1e-12)
        u = np.clip(u, 1.0 / (1 + np.exp(ZC)), 1.0 - 1.0 / (1 + np.exp(ZC)))
        return np.log(u / (1 - u))

    n0 = X0.shape[0]
    pad = (-n0) % 64
    if pad:
        X0 = np.concatenate([X0, X0[: pad]], 0)
    Z = zof(X0)
    F = ~frozen(X0)
    # screen all at full fidelity
    f_all = np.empty(Z.shape[0])
    for i in range(0, Z.shape[0], 64):
        f, _ = ctx.eval_z(Z[i:i + 64])
        f_all[i:i + 64] = f
    order = np.argsort(f_all)
    N = 256
    idx = order[:N]
    if len(idx) < N:
        idx = np.resize(idx, N)
    z = Z[idx].copy()
    Fm = F[idx].copy()
    fcur = f_all[idx].copy()

    def init_state(n):
        return (np.zeros((n, M, dim)), np.zeros((n, M, dim)),
                np.zeros((n, M)), np.zeros((n, M), bool))

    S, Y, R, V = init_state(N)
    g = np.zeros((N, dim))
    have_g = False
    tstep = np.ones(N)
    delta = 0.5
    B = float(ctx.budget) if ctx.budget else 900.0

    def evalrows(zz):
        fs = np.empty(zz.shape[0])
        gs = np.empty_like(zz)
        for i in range(0, zz.shape[0], 64):
            a, b = ctx.eval_z(zz[i:i + 64])
            fs[i:i + 64] = a
            gs[i:i + 64] = b
        return fs, gs

    def direction(g, S, Y, R, V):
        n = g.shape[0]
        q = g.copy()
        a = np.zeros((n, M))
        for i in range(M - 1, -1, -1):
            a[:, i] = R[:, i] * np.einsum('nd,nd->n', S[:, i], q) * V[:, i]
            q -= a[:, i:i + 1] * Y[:, i]
        gam = np.ones(n)
        last = V[:, M - 1]
        sy = np.einsum('nd,nd->n', S[:, M - 1], Y[:, M - 1])
        yy = np.einsum('nd,nd->n', Y[:, M - 1], Y[:, M - 1]) + 1e-30
        gam = np.where(last, sy / yy, 1.0)
        r = q * gam[:, None]
        for i in range(M):
            b = R[:, i] * np.einsum('nd,nd->n', Y[:, i], r) * V[:, i]
            r += S[:, i] * ((a[:, i] - b) * V[:, i])[:, None]
        d = -r
        bad = np.einsum('nd,nd->n', d, g) >= 0
        d[bad] = -g[bad]
        return d

    f, g = evalrows(z)
    g = g * Fm
    fcur = f.copy()
    stage = 0
    while True:
        frac = ctx.remaining() / B
        if stage == 0 and frac < 0.6:
            keep = np.argsort(fcur)[:128]
            stage = 1
        elif stage == 1 and frac < 0.35:
            keep = np.argsort(fcur)[:64]
            stage = 2
        else:
            keep = None
        if keep is not None:
            z, Fm, fcur, g = z[keep], Fm[keep], fcur[keep], g[keep]
            S, Y, R, V = S[keep], Y[keep], R[keep], V[keep]
            tstep = tstep[keep]
        d = direction(g, S, Y, R, V) * Fm
        mx = np.max(np.abs(d), axis=1) + 1e-30
        cap = np.minimum(1.0, delta / mx) * tstep
        zn = np.clip(z + cap[:, None] * d, -ZC, ZC)
        fn, gn = evalrows(zn)
        gn = gn * Fm
        ok = np.isfinite(fn) & (fn < fcur)
        s = zn - z
        y = gn - g
        sy = np.einsum('nd,nd->n', s, y)
        upd = ok & (sy > 1e-12)
        if upd.any():
            ii = np.where(upd)[0]
            S[ii] = np.roll(S[ii], -1, axis=1)
            Y[ii] = np.roll(Y[ii], -1, axis=1)
            R[ii] = np.roll(R[ii], -1, axis=1)
            V[ii] = np.roll(V[ii], -1, axis=1)
            S[ii, M - 1] = s[ii]
            Y[ii, M - 1] = y[ii]
            R[ii, M - 1] = 1.0 / sy[ii]
            V[ii, M - 1] = True
        z = np.where(ok[:, None], zn, z)
        g = np.where(ok[:, None], gn, g)
        fcur = np.where(ok, fn, fcur)
        tstep = np.where(ok, np.minimum(1.0, tstep * 2.0), tstep * 0.3)
        reset = (~ok) & (tstep < 1e-3)
        if reset.any():
            V[reset] = False
            tstep[reset] = 1.0
            # fall back to a small steepest-descent step next time
            S[reset] = 0
            Y[reset] = 0

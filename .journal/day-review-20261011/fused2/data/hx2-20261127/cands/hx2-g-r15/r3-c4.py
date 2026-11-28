import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    r = ub - lb
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    nt = ~tm
    rng = ctx.rng
    T0 = max(ctx.remaining(), 1.0)

    def ev(X):
        n = len(X)
        m = (-n) % 64
        if m:
            X = np.concatenate([X, np.tile(X[:1], (m, 1))], 0)
        f, g = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6, neginf=1e6)[:n]
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)[:n]
        return f, g

    def sig(Z):
        return 1.0 / (1.0 + np.exp(-np.clip(Z, -30, 30)))

    A = np.array(ctx.transplant_all(), float)
    A[:, tm] = np.clip(np.round(A[:, tm] / 180.0) * 180.0, lb[tm], ub[tm])
    A[:, nt] = np.clip(A[:, nt], lb[nt] + 1e-4 * r[nt], ub[nt] - 1e-4 * r[nt])
    T = A[:, tm].copy()
    Z = np.zeros_like(A)
    u = np.clip((A[:, nt] - lb[nt]) / r[nt], 1e-4, 1 - 1e-4)
    Z[:, nt] = np.log(u / (1 - u))
    n = len(A)

    def build(Z, T):
        X = lb + r * sig(Z)
        X[:, tm] = T
        return X

    X = build(Z, T)
    F = np.empty(n)
    G = np.empty((n, dim))
    for i in range(0, n, 512):
        F[i:i + 512], G[i:i + 512] = ev(X[i:i + 512])

    D = np.full((n, dim), 0.1)
    D[:, tm] = 0.0
    Dt = np.zeros((n, dim))
    Zb, Tb, Fb, Gb = Z.copy(), T.copy(), F.copy(), G.copy()
    Gp = G.copy()
    Gp[:] = 0.0
    dmin, dmax = 1e-4, 0.5
    stage = 1
    P = n
    comps = [k.split("|")[0] for k in ctx.keys]
    uniq = {}
    blk = np.array([uniq.setdefault(c, len(uniq)) for c in comps])
    nb = len(uniq)
    it = 0
    tmin, tmax, t0 = 2e-6, 2e-4, 2e-5

    def cull(k):
        o = np.argsort(Fb)[:k]
        return o

    def sel(o):
        nonlocal Z, T, F, G, D, Dt, Zb, Tb, Fb, Gb, Gp
        Z, T, Zb, Tb = Zb[o].copy(), Tb[o].copy(), Zb[o].copy(), Tb[o].copy()
        F, G, Fb, Gb = Fb[o].copy(), Gb[o].copy(), Fb[o].copy(), Gb[o].copy()
        D = np.full((len(o), dim), 0.08)
        D[:, tm] = 0.0
        Dt = np.zeros((len(o), dim))
        Gp = np.zeros_like(G)

    while True:
        el = (T0 - ctx.remaining()) / T0
        if stage == 1 and (el > 0.22 or it >= 60):
            stage = 2
            sel(cull(256))
        elif stage == 2 and el > 0.50:
            stage = 3
            sel(cull(64))
        elif stage == 3 and el > 0.82:
            stage = 4
            o = cull(32)
            o2 = np.concatenate([o, o])
            sel(o2)
            Dt[32:, tm] = t0
        it += 1
        # iRprop- update
        sg = np.sign(G * Gp)
        D = np.where(sg > 0, D * 1.2, np.where(sg < 0, D * 0.5, D))
        D[:, nt] = np.clip(D[:, nt], dmin, dmax)
        D[:, tm] = 0.0
        if stage == 4:
            Dt = np.where(sg > 0, Dt * 1.2, np.where(sg < 0, Dt * 0.5, Dt))
            Dt[:, tm] = np.clip(Dt[:, tm], tmin, tmax)
            Dt[:32] = 0.0
            Dt[:, nt] = 0.0
        Gu = np.where(sg < 0, 0.0, G)
        Gp = Gu.copy()
        Z = Z - np.sign(Gu) * D
        Tn = T.copy()
        if stage == 4:
            Tn = np.clip(T - np.sign(Gu[:, tm]) * Dt[:, tm] * r[tm], lb[tm], ub[tm])
        T = Tn
        X = build(Z, T)
        F, G = ev(X)
        imp = F < Fb
        Zb[imp], Tb[imp], Fb[imp], Gb[imp] = Z[imp], T[imp], F[imp], G[imp]
        bad = F > Fb + 1.0
        if bad.any():
            Z[bad], T[bad], F[bad], G[bad] = Zb[bad], Tb[bad], Fb[bad], Gb[bad]
            D[bad] *= 0.5
            Dt[bad] *= 0.5
            Gp[bad] = 0.0
        if stage == 3 and it % 25 == 0:
            o = np.argsort(Fb)
            top = o[:32]
            for w in o[-16:]:
                a, b = rng.choice(top, 2, replace=False)
                pick = (rng.random(nb) < 0.5)[blk]
                Z[w] = np.where(pick, Zb[a], Zb[b])
                T[w] = np.where(pick[tm], Tb[a], Tb[b])
                D[w] = 0.08
                D[w, tm] = 0.0
                Gp[w] = 0.0
                Xw = build(Z[w:w + 1], T[w:w + 1])
                Fw, Gw = ev(Xw)
                F[w], G[w] = Fw[0], Gw[0]
                if F[w] < Fb[w] or True:
                    Zb[w], Tb[w], Fb[w], Gb[w] = Z[w], T[w], F[w], G[w]
        if it % 40 == 0:
            ctx.log("it", it, "stage", stage, "best", float(Fb.min()), "median", float(np.median(Fb)))

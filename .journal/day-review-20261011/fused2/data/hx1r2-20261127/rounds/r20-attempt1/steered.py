import numpy as np


def search(ctx):
    tm = np.asarray(ctx.tuning_mask, bool)
    free = ~tm
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    D = lb.shape[0]
    W = 0.05
    EPS = 1e-3
    UMAX = 40.0
    span = ub - lb

    def clean(f):
        return np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6, neginf=1e6)

    def make_z(P, base):
        # P: tunings hold offsets u, others hold z
        Z = P.copy()
        xt = base + W * P
        xt = np.clip(xt, lb + EPS, ub - EPS)
        zt = np.log((xt - lb) / (ub - xt))
        Z[:, tm] = zt[:, tm]
        return Z, xt

    def evalp(P, base):
        n = P.shape[0]
        pad = (-n) % 64
        if pad:
            P = np.concatenate([P, np.repeat(P[-1:], pad, axis=0)], 0)
            base = np.concatenate([base, np.repeat(base[-1:], pad, axis=0)], 0)
        Z, xt = make_z(P, base)
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z(Z[i:i + 64])
            fs.append(clean(f))
            gs.append(np.nan_to_num(np.asarray(g, float)))
        f = np.concatenate(fs)
        g = np.concatenate(gs)
        dxdz = (xt - lb) * (ub - xt) / span
        gu = g / np.maximum(dxdz, 1e-9) * W
        gu = np.clip(gu, -1e12, 1e12)
        G = g.copy()
        G[:, tm] = gu[:, tm]
        return f[:n], G[:n]

    def clipP(P, base):
        P = np.clip(P, -12, 12) * free + P * tm
        ulo = np.maximum((lb + EPS - base) / W, -UMAX)
        uhi = np.minimum((ub - EPS - base) / W, UMAX)
        Pt = np.clip(P, ulo, uhi)
        return np.where(tm[None, :], Pt, np.clip(P, -12, 12))

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())), float)
    X0 = np.clip(X0, lb + EPS, ub - EPS)
    Zall = np.log((X0 - lb) / (ub - X0))
    P = np.where(tm[None, :], 0.0, np.clip(Zall, -12, 12))
    base = X0.copy()
    P = clipP(P, base)
    f, _ = evalp(P, base)
    order = np.argsort(f)
    sel = order[:256]
    P, base = P[sel], base[sel]
    if P.shape[0] < 256:
        k = 256 - P.shape[0]
        ii = ctx.rng.integers(0, P.shape[0], k)
        e = P[ii] + ctx.rng.normal(0, 0.3, (k, D)) * free
        P = np.concatenate([P, e], 0)
        base = np.concatenate([base, base[ii]], 0)
        P = clipP(P, base)

    t0 = ctx.elapsed()
    total = max(ctx.remaining(), 1.0)
    t1 = t0 + 0.35 * total
    t2 = t0 + 0.60 * total

    def adam_phase(P, base, deadline, ntot):
        m = np.zeros_like(P)
        v = np.zeros_like(P)
        s = 0
        bestP = P.copy()
        bestf = np.full(P.shape[0], np.inf)
        while ctx.elapsed() < deadline:
            s += 1
            f, g = evalp(P, base)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestP[imp] = P[imp]
            m, v, d = ctx.adam(m, v, g, s)
            P = clipP(P - ctx.lr(min(s, ntot), ntot) * d, base)
        return bestP, bestf

    P, fz = adam_phase(P, base, t1, 300)
    keep = np.argsort(fz)[:128]
    P, base = P[keep], base[keep]
    P, fz = adam_phase(P, base, t2, 400)
    keep = np.argsort(fz)[:64]
    P, base = P[keep].copy(), base[keep].copy()

    bestP = P.copy()
    bestf = np.full(64, np.inf)
    m = np.zeros_like(P)
    v = np.zeros_like(P)
    stall = np.zeros(64, int)
    nrel = np.zeros(64, int)
    s = 0
    fr = free.astype(float)
    while True:
        s += 1
        f, g = evalp(P, base)
        imp = f < bestf - 1e-6
        bestf = np.where(imp, f, bestf)
        bestP[imp] = P[imp]
        stall = np.where(imp, 0, stall + 1)
        m, v, d = ctx.adam(m, v, g, s)
        step = 0.05 * d
        P = clipP(P - step, base)
        st = stall >= 25
        if st.any():
            for i in np.where(st)[0]:
                P[i] = bestP[i]
                k = nrel[i] % 3
                if k == 1:
                    sl = (ctx.rng.random(D) < 0.3)
                    P[i] = P[i] + sl * ctx.rng.normal(0, 0.5, D) * np.where(tm, 4.0, 1.0)
                else:
                    P[i] = P[i] + 0.4 * np.sign(P[i]) * fr
                P[i] = clipP(P[i][None, :], base[i][None, :])[0]
                m[i] = 0
                v[i] = 0
                stall[i] = 0
                nrel[i] += 1

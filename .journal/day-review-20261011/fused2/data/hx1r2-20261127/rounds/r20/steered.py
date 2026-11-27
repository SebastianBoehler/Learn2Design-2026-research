import numpy as np


def search(ctx):
    tm = np.asarray(ctx.tuning_mask, bool)
    free = ~tm
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    rng = ctx.rng
    dim = ctx.dim
    W = 0.01
    UMIN, UMAX = -2.3, 10.0
    U0 = np.log(0.2)

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())), float)
    S0 = np.where(X0 >= 0, 1.0, -1.0)
    Z0 = np.clip(np.asarray(ctx.to_z(X0), float), -12, 12)
    P0 = np.where(tm[None, :], U0, Z0)

    def decode(P, S):
        Zf = np.where(tm[None, :], 0.0, P)
        Xz = np.asarray(ctx.to_x(Zf), float)
        d = W * np.exp(np.clip(P, UMIN, UMAX))
        bound = np.where(S > 0, ub[None, :], lb[None, :])
        xt = bound - S * d
        X = np.where(tm[None, :], xt, Xz)
        Z = np.clip(np.asarray(ctx.to_z(X), float), -15, 15)
        return Z, d

    def evalP(P, S):
        n = P.shape[0]
        pad = (-n) % 64
        if pad:
            P = np.concatenate([P, np.repeat(P[-1:], pad, 0)], 0)
            S = np.concatenate([S, np.repeat(S[-1:], pad, 0)], 0)
        Z, d = decode(P, S)
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z(Z[i:i + 64])
            fs.append(np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6, neginf=1e6))
            gs.append(np.nan_to_num(np.asarray(g, float)))
        f = np.concatenate(fs)
        gz = np.concatenate(gs)
        xe = np.asarray(ctx.to_x(Z), float)
        s = np.clip((xe - lb) / (ub - lb), 0, 1)
        dxdz = (ub - lb) * s * (1 - s)
        gx = gz / np.maximum(dxdz, 1e-14)
        gu = gx * (-S) * d
        g = np.where(tm[None, :], gu, gz)
        g = np.nan_to_num(g)
        return f[:n], g[:n]

    def clipP(P):
        return np.where(tm[None, :], np.clip(P, UMIN, UMAX), np.clip(P, -12, 12))

    # prescreen all resonant transplants
    f0, _ = evalP(P0, S0)
    order = np.argsort(f0)
    seen = set()
    keep = []
    for i in order:
        key = round(float(f0[i]), 5)
        if key in seen:
            continue
        seen.add(key)
        keep.append(i)
        if len(keep) >= 256:
            break
    P = P0[keep].copy()
    S = S0[keep].copy()
    if P.shape[0] < 256:
        k = 256 - P.shape[0]
        idx = rng.integers(0, P.shape[0], k)
        extra = P[idx] + rng.normal(0, 0.3, (k, dim)) * free[None, :]
        P = np.concatenate([P, clipP(extra)], 0)
        S = np.concatenate([S, S[idx]], 0)

    t0 = ctx.elapsed()
    total = max(ctx.remaining(), 1.0)
    t1 = t0 + 0.30 * total
    t2 = t0 + 0.55 * total

    def adam_phase(P, S, deadline, ntot):
        m = np.zeros_like(P)
        v = np.zeros_like(P)
        s = 0
        bestP = P.copy()
        bestf = np.full(P.shape[0], np.inf)
        while ctx.elapsed() < deadline:
            s += 1
            f, g = evalP(P, S)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestP[imp] = P[imp]
            m, v, dr = ctx.adam(m, v, g, s)
            lr = ctx.lr(min(s, ntot), ntot)
            step = dr * np.where(tm, 0.5 * lr, lr)[None, :]
            P = clipP(P - step)
        return bestP, bestf

    P, fz = adam_phase(P, S, t1, 300)
    k = np.argsort(fz)[:128]
    P, S = P[k], S[k]
    P, fz = adam_phase(P, S, t2, 400)
    k = np.argsort(fz)[:64]
    P, S = P[k].copy(), S[k].copy()

    bestP = P.copy()
    bestf = np.full(64, np.inf)
    m = np.zeros_like(P)
    v = np.zeros_like(P)
    stall = np.zeros(64, int)
    nrel = np.zeros(64, int)
    s = 0
    lrvec = np.where(tm, 0.03, 0.05)[None, :]
    while True:
        s += 1
        f, g = evalP(P, S)
        imp = f < bestf - 1e-6
        bestf = np.where(imp, f, bestf)
        bestP[imp] = P[imp]
        stall = np.where(imp, 0, stall + 1)
        m, v, dr = ctx.adam(m, v, g, s)
        P = clipP(P - dr * lrvec)
        st = np.where(stall >= 25)[0]
        for i in st:
            P[i] = bestP[i]
            k = nrel[i] % 3
            if k == 0:
                P[i] = P[i] + 0.4 * np.sign(P[i]) * free
            elif k == 1:
                sel = (rng.random(dim) < 0.3) & free
                P[i] = P[i] + sel * rng.normal(0, 0.5, dim)
            else:
                P[i] = P[i] + 0.4 * np.sign(P[i]) * free
                P[i] = np.where(tm, np.minimum(P[i], U0 + 1.0), P[i])
            P[i] = clipP(P[i][None, :])[0]
            m[i] = 0
            v[i] = 0
            stall[i] = 0
            nrel[i] += 1

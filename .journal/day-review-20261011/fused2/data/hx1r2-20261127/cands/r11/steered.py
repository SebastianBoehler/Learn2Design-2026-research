import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    kinds = np.array([str(k) for k in ctx.kinds])
    groups = [np.where(kinds == k)[0] for k in sorted(set(kinds.tolist()))]
    T0 = ctx.remaining()
    t0 = ctx.elapsed()

    def ev(X):
        n = len(X)
        M = np.empty(n)
        G = np.empty((n, dim))
        for i in range(0, n, 64):
            m, g = ctx.eval_x(X[i:i + 64])
            M[i:i + 64] = np.asarray(m)
            G[i:i + 64] = np.asarray(g)
        M = np.where(np.isfinite(M), M, 1e6)
        G = np.nan_to_num(G, nan=0.0, posinf=0.0, neginf=0.0)
        return M, G

    def pad(X):
        n = len(X)
        k = max(64, -(-n // 64) * 64)
        if k != n:
            X = np.concatenate([X, X[rng.integers(0, n, k - n)]])
        return X

    def step(X, G, m, v, t, lnt, lt):
        s = np.clip((X - lb) / span, 1e-4, 1 - 1e-4)
        dxdz = span * s * (1 - s)
        Gm = np.where(tm, G / dxdz, G)
        m, v, d = ctx.adam(m, v, Gm, t)
        Z = np.asarray(ctx.to_z(np.clip(X, lb + 1e-7 * span, ub - 1e-7 * span)))
        Xn = np.asarray(ctx.to_x(Z - lnt * d))
        Xt = np.clip(X - lt * d, lb, ub)
        return np.where(tm, Xt, Xn), m, v

    def adam_stage(X, frac_end, lt0, lt1, lnt0, lnt1):
        n = len(X)
        m = np.zeros((n, dim))
        v = np.zeros((n, dim))
        bestM = np.full(n, np.inf)
        bestX = X.copy()
        ts = ctx.elapsed()
        te = t0 + frac_end * T0
        t = 0
        while True:
            t += 1
            M, G = ev(X)
            imp = M < bestM
            bestM[imp] = M[imp]
            bestX[imp] = X[imp]
            p = min(1.0, (ctx.elapsed() - ts) / max(te - ts, 1e-3))
            if p >= 1.0:
                break
            lt = lt0 * (lt1 / lt0) ** p
            lnt = lnt0 * (lnt1 / lnt0) ** p
            X, m, v = step(X, G, m, v, t, lnt, lt)
        return bestX, bestM

    # ---- start: resonance-snapped library transplants
    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(np.asarray(ctx.resonate(X0)), lb, ub)
    X0 = pad(X0)
    M0, _ = ev(X0)
    order = np.argsort(M0)
    X = pad(X0[order[:512]])
    ctx.log("start best", float(M0.min()), "n", len(X0))

    # ---- stage 1 and 2: successive halving in time
    X, M = adam_stage(X, 0.12, 0.3, 0.03, 0.2, 0.1)
    o = np.argsort(M)
    X = pad(X[o[:256]])
    ctx.log("stage1", float(M[o[0]]), ctx.best()[0])
    X, M = adam_stage(X, 0.40, 0.1, 0.01, 0.1, 0.02)
    o = np.argsort(M)
    X = X[o[:128]].copy()
    cur = M[o[:128]].copy()
    X = pad(X)
    cur = np.concatenate([cur, cur[:len(X) - len(cur)]]) if len(cur) < len(X) else cur
    ctx.log("stage2", float(cur.min()), ctx.best()[0])

    # ---- flooding phase
    n = len(X)
    base = cur.copy()
    ts = ctx.elapsed()
    te = t0 + T0
    B = 10
    d0, kap = 0.2, 0.15
    it = 0
    while True:
        it += 1
        tau = float(np.clip((ctx.elapsed() - ts) / max(te - ts, 1e-3), 0, 1))
        level = base + d0 * (1 - tau) - kap * tau
        # lock-coherent perturbation
        C = X.copy()
        for i in range(n):
            if rng.random() < 0.5:
                mask = rng.random(dim) < 0.1
                C[i] = np.where(mask & tm, C[i] + rng.normal(0, 0.05, dim), C[i])
                nt = mask & ~tm
                if nt.any():
                    z = np.asarray(ctx.to_z(np.clip(C[i:i + 1], lb + 1e-7 * span,
                                                    ub - 1e-7 * span)))[0]
                    z = z + np.where(nt, rng.normal(0, 0.3, dim), 0.0)
                    xn = np.asarray(ctx.to_x(z[None]))[0]
                    C[i] = np.where(nt, xn, C[i])
            else:
                j = int(rng.integers(0, n))
                g = groups[int(rng.integers(0, len(groups)))]
                C[i, g] = X[j, g]
        C = np.clip(C, lb, ub)
        # short Adam burst
        m = np.zeros((n, dim))
        v = np.zeros((n, dim))
        bM = np.full(n, np.inf)
        bX = C.copy()
        Xc = C
        for k in range(B + 1):
            M, G = ev(Xc)
            imp = M < bM
            bM[imp] = M[imp]
            bX[imp] = Xc[imp]
            if k < B:
                Xc, m, v = step(Xc, G, m, v, k + 1, 0.05, 0.02)
        acc = (bM <= level) & (bM < 1000)
        X[acc] = bX[acc]
        cur[acc] = bM[acc]
        # re-seed rows stranded above the water
        stuck = cur > level + 0.3
        if stuck.any():
            top = np.argsort(cur)[:max(2, n // 4)]
            for i in np.where(stuck)[0]:
                j = int(top[rng.integers(0, len(top))])
                X[i] = X[j]
                cur[i] = cur[j]
                base[i] = cur[j]
        if it % 5 == 0:
            ctx.log("it", it, "tau", round(tau, 2), "acc", int(acc.sum()),
                    "cur_min", float(cur.min()), "best", ctx.best()[0])

import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    span = ub - lb
    d = ctx.dim
    delta = 2e-6 * span
    w = 0.05
    rng = ctx.rng
    M = 8

    def pad64(A):
        n = A.shape[0]
        r = (-n) % 64
        if r:
            A = np.concatenate([A, A[rng.integers(0, n, r)]], 0)
        return A

    def ev_x(X):
        f, g = ctx.eval_x(X)
        return np.asarray(f, float), np.asarray(g, float)

    # ---- initial screen of snapped library transplants
    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())), float)
    X0 = np.clip(X0, lb + delta, ub - delta)
    X0 = pad64(X0)
    fs = []
    for i in range(0, X0.shape[0], 512):
        f, _ = ev_x(X0[i:i + 512])
        fs.append(f)
    f0 = np.concatenate(fs)
    f0 = np.where(np.isfinite(f0), f0, 1e9)
    order = np.argsort(f0)
    K = 256
    sel = order[:K]
    if len(sel) < K:
        sel = np.concatenate([sel, sel[rng.integers(0, len(sel), K - len(sel))]])
    X = X0[sel].copy()
    # jitter duplicates' non-tuning coordinates slightly
    if len(set(order[:K].tolist())) < K:
        seen = set()
        for i, s in enumerate(sel):
            if s in seen:
                zz = np.log((X[i] - lb) / (ub - X[i]))
                zz = zz + 0.05 * rng.standard_normal(d) * (~tm)
                X[i] = lb + span / (1 + np.exp(-zz))
            seen.add(s)
    X = np.clip(X, lb + delta, ub - delta)

    anchor = X.copy()
    p = np.clip((X - lb) / span, 1e-9, 1 - 1e-9)
    y = np.where(tm, 0.0, np.log(p / (1 - p)))

    sc = np.where(tm, 1.0, 0.02)

    def to_x(y, anchor):
        xn = lb + span / (1 + np.exp(-np.clip(y, -14, 14)))
        xt = anchor + w * y
        return np.clip(np.where(tm, xt, xn), lb + delta, ub - delta)

    def evaluate(y, anchor):
        x = to_x(y, anchor)
        f, gz = ev_x(x)
        dxdz = (x - lb) * (ub - x) / span
        g = np.where(tm, gz * w / np.maximum(dxdz, 1e-12), gz)
        g = np.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
        f = np.where(np.isfinite(f), f, 1e9)
        return x, f, g

    def sync(y, x, anchor):
        return np.where(tm, (x - anchor) / w, np.clip(y, -14, 14))

    def init_state(n):
        return (np.zeros((M, n, d)), np.zeros((M, n, d)), np.zeros((M, n)))

    x, f, g = evaluate(y, anchor)
    y = sync(y, x, anchor)
    n = y.shape[0]
    S, Yh, rho = init_state(n)
    Delta = np.full(n, 5.0)
    fails = np.zeros(n, int)
    it = 0

    while True:
        it += 1
        # ---- successive halving
        if it == 120 or it == 260:
            keep = 128 if it == 120 else 64
            idx = np.argsort(f)[:keep]
            y, anchor, f, g = y[idx], anchor[idx], f[idx], g[idx]
            S, Yh, rho = S[:, idx], Yh[:, idx], rho[:, idx]
            Delta, fails = Delta[idx], fails[idx]
            n = keep

        # ---- two-loop recursion
        q = g.copy()
        a = np.zeros((M, n))
        for i in range(M - 1, -1, -1):
            a[i] = rho[i] * np.sum(S[i] * q, 1)
            q = q - a[i][:, None] * Yh[i]
        gamma = np.ones(n)
        have = rho[-1] > 0
        yy = np.sum(Yh[-1] ** 2, 1)
        sy = np.sum(S[-1] * Yh[-1], 1)
        gamma = np.where(have & (yy > 0), sy / np.maximum(yy, 1e-300), 1.0)
        r = gamma[:, None] * q
        for i in range(M):
            b = rho[i] * np.sum(Yh[i] * r, 1)
            r = r + S[i] * (a[i] - b)[:, None]
        dirn = -r
        bad = np.sum(dirn * g, 1) >= 0
        dirn = np.where(bad[:, None], -g, dirn)
        ratio = np.max(np.abs(dirn) / sc, 1)
        ratio = np.maximum(ratio, 1e-30)
        fac = np.minimum(1.0, Delta / ratio)
        step = dirn * fac[:, None]

        ynew = y + step
        xn, fn, gn = evaluate(ynew, anchor)
        ynew = sync(ynew, xn, anchor)
        acc = (fn < f) & np.isfinite(fn)

        s_vec = ynew - y
        yg = gn - g
        curv = np.sum(s_vec * yg, 1)
        ok = acc & (curv > 1e-10 * np.linalg.norm(s_vec, axis=1) * np.linalg.norm(yg, axis=1))
        if ok.any():
            S[:-1, ok] = S[1:, ok]
            Yh[:-1, ok] = Yh[1:, ok]
            rho[:-1, ok] = rho[1:, ok]
            S[-1, ok] = s_vec[ok]
            Yh[-1, ok] = yg[ok]
            rho[-1, ok] = 1.0 / curv[ok]

        y = np.where(acc[:, None], ynew, y)
        f = np.where(acc, fn, f)
        g = np.where(acc[:, None], gn, g)
        Delta = np.where(acc, np.minimum(Delta * 1.6, 100.0), np.maximum(Delta * 0.4, 1e-3))
        fails = np.where(acc, 0, fails + 1)
        reset = fails >= 3
        if reset.any():
            rho[:, reset] = 0.0
            S[:, reset] = 0.0
            Yh[:, reset] = 0.0
            Delta[reset] = np.maximum(Delta[reset], 1.0)
            fails[reset] = 0
        if it % 25 == 0:
            ctx.log("it", it, "best", float(np.min(f)), "med", float(np.median(f)),
                    "t", round(ctx.elapsed(), 1))

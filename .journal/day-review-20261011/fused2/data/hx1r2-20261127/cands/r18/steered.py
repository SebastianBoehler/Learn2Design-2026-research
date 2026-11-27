import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    dim = ctx.dim
    tm = np.array([kd == "tuning" for kd in ctx.kinds], bool)
    a = 0.01
    eps = 0.003
    T0 = ctx.remaining()

    X0 = np.asarray(ctx.transplant_all(), float)
    if X0.ndim != 2 or len(X0) == 0:
        X0 = lb + span * ctx.rng.random((256, dim))
    X0 = np.clip(X0, lb, ub)

    kmin = np.ceil(lb / 180.0 - 1e-9)
    kmax = np.floor(ub / 180.0 + 1e-9)
    bad = kmax < kmin
    kmin = np.where(bad, 0, kmin)
    kmax = np.where(bad, 0, kmax)

    def pad(arr, n):
        m = (-n) % 64
        if m:
            idx = np.arange(m) % n
            arr = np.concatenate([arr, arr[idx]], 0)
        return arr

    def ranges(K):
        dlo = np.maximum(-90.0, lb + eps - 180.0 * K)
        dhi = np.minimum(90.0, ub - eps - 180.0 * K)
        dlo = np.minimum(dlo, dhi)
        return np.arcsinh(dlo / a), np.arcsinh(dhi / a)

    def tox(W, K):
        Xz = lb + span / (1.0 + np.exp(-W))
        Xt = 180.0 * K + a * np.sinh(np.clip(W, -12, 12))
        X = np.where(tm, Xt, Xz)
        return np.clip(X, lb, ub)

    def grad_w(X, g, W):
        s = np.clip((X - lb) / span, 0, 1)
        dxdz = np.maximum(span * s * (1 - s), 1e-7)
        gt = g / dxdz * a * np.cosh(np.clip(W, -12, 12))
        out = np.where(tm, gt, g)
        return np.nan_to_num(out, nan=0.0, posinf=0.0, neginf=0.0)

    def select(vals, k):
        vals = np.nan_to_num(np.asarray(vals, float), nan=1e9, posinf=1e9)
        order = np.argsort(vals)
        seen = set()
        out = []
        rest = []
        for i in order:
            key = round(float(vals[i]), 5)
            if key in seen:
                rest.append(i)
                continue
            seen.add(key)
            out.append(i)
            if len(out) >= k:
                break
        if len(out) < k:
            out.extend(rest[: k - len(out)])
        return np.array(out, int)

    # snap to nearest resonance
    K = np.clip(np.round(X0 / 180.0), kmin, kmax)
    K = np.where(tm, K, 0.0)
    Z = np.clip(np.asarray(ctx.to_z(X0), float), -12, 12)
    ulo, uhi = ranges(K)
    W = np.where(tm, np.clip(0.0, ulo, uhi), Z)
    W = np.where(tm, np.clip(W, ulo, uhi), W)

    # prescreen
    n0 = len(W)
    Wp, Kp = pad(W, n0), pad(K, n0)
    Xp = tox(Wp, Kp)
    mer, _ = ctx.eval_x(Xp)
    mer = np.asarray(mer, float)[: len(Wp)]
    mer = np.nan_to_num(mer, nan=1e9, posinf=1e9)
    keep = select(mer[:n0], min(512, n0))
    W, K = Wp[keep], Kp[keep]
    best_m = mer[keep].copy()
    n = len(W)
    W, K, best_m = pad(W, n), pad(K, n), pad(best_m, n)

    m = np.zeros_like(W)
    v = np.zeros_like(W)
    t = 0
    stage = 0
    cuts = [0.12, 0.30, 0.55]
    sizes = [256, 128, 64]

    while True:
        f = 1.0 - ctx.remaining() / T0
        if stage < len(cuts) and f >= cuts[stage]:
            k = sizes[stage]
            idx = select(best_m, k)
            W, K, m, v = W[idx], K[idx], m[idx], v[idx]
            best_m = best_m[idx]
            stage += 1
            n = len(W)
            if n % 64:
                W, K, m, v, best_m = (pad(x, n) for x in (W, K, m, v, best_m))
        t += 1
        X = tox(W, K)
        mer, g = ctx.eval_x(X)
        mer = np.nan_to_num(np.asarray(mer, float), nan=1e9, posinf=1e9)
        g = np.asarray(g, float)
        best_m = np.minimum(best_m, mer)
        gw = grad_w(X, g, W)
        m, v, d = ctx.adam(m, v, gw, t)
        lr = 0.2 * (1.0 - f) + 0.02 * f
        W = W - lr * d
        ulo, uhi = ranges(K)
        W = np.where(tm, np.clip(W, ulo, uhi), np.clip(W, -12, 12))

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

    def clipw(W, K):
        ulo, uhi = ranges(K)
        return np.where(tm, np.clip(W, ulo, uhi), np.clip(W, -12, 12))

    # snap library to resonance
    K = np.clip(np.round(X0 / 180.0), kmin, kmax)
    K = np.where(tm, K, 0.0)
    Z = np.clip(np.asarray(ctx.to_z(X0), float), -12, 12)
    W = clipw(np.where(tm, 0.0, Z), K)

    # prescreen
    n = len(W)
    Wp, Kp = pad(W, n), pad(K, n)
    mer, _ = ctx.eval_x(tox(Wp, Kp))
    mer = np.asarray(mer, float)[: len(Wp)]
    order = np.argsort(mer)
    keep = []
    seen = set()
    for i in order:
        key = round(float(mer[i]), 5)
        if key in seen and mer[i] < 900:
            continue
        seen.add(key)
        keep.append(i)
        if len(keep) >= 512:
            break
    keep = np.array(keep, int)
    W, K = Wp[keep], Kp[keep]
    best_m = mer[keep].copy()
    n = len(W)
    W, K, best_m = pad(W, n), pad(K, n), pad(best_m, n)
    Wb = W.copy()

    m = np.zeros_like(W)
    v = np.zeros_like(W)
    t = 0
    stage = 0
    cuts = [0.12, 0.30, 0.55]
    sizes = [256, 128, 64]
    clone_done = False

    while True:
        f = 1.0 - ctx.remaining() / T0
        f = min(max(f, 0.0), 1.0)
        if stage < len(cuts) and f >= cuts[stage]:
            k = sizes[stage]
            idx = np.argsort(best_m)[:k]
            W, K, m, v, best_m, Wb = (x[idx] for x in (W, K, m, v, best_m, Wb))
            stage += 1
            n = len(W)
            if n % 64:
                W, K, m, v, best_m, Wb = (pad(x, n) for x in (W, K, m, v, best_m, Wb))
        if stage == len(cuts) and f >= 0.75 and not clone_done:
            clone_done = True
            n = len(W)
            idx = np.argsort(best_m)
            top = idx[: max(4, n // 8)]
            bot = idx[n // 2:]
            for j, r in enumerate(bot):
                s = top[j % len(top)]
                noise = ctx.rng.normal(0.0, 0.15, size=dim) * (~tm)
                W[r] = clipw(Wb[s] + noise, K[s])
                K[r] = K[s]
                Wb[r] = W[r]
                best_m[r] = best_m[s]
                m[r] = 0.0
                v[r] = v[s]

        t += 1
        X = tox(W, K)
        mer, g = ctx.eval_x(X)
        mer = np.asarray(mer, float)
        g = np.asarray(g, float)
        imp = mer < best_m
        if imp.any():
            Wb[imp] = W[imp]
            best_m[imp] = mer[imp]
        if t % 40 == 0:
            lost = mer > best_m + 0.25
            if lost.any():
                W[lost] = Wb[lost]
                m[lost] = 0.0
                mer = np.where(lost, best_m, mer)
                g = np.where(lost[:, None], 0.0, g)
        gw = grad_w(X, g, W)
        m, v, d = ctx.adam(m, v, gw, t)
        lr = 0.2 * (1.0 - f) + 0.02 * f
        W = clipw(W - lr * d, K)

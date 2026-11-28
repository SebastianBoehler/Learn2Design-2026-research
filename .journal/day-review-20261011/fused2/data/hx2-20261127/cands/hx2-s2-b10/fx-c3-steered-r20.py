import numpy as np


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, dtype=np.float64)
    ub = np.asarray(ctx.ub, dtype=np.float64)
    rngw = ub - lb
    tmask = np.asarray(ctx.tuning_mask, dtype=bool)
    eps = 1e-3

    def to_u(X):
        return np.clip((X - lb) / rngw, eps, 1 - eps)

    def to_x(U):
        return lb + rngw * U

    def evaluate(U):
        f, g = ctx.eval_x(to_x(U))
        f = np.nan_to_num(np.asarray(f, dtype=np.float64), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.asarray(g, dtype=np.float64), nan=0.0, posinf=0.0, neginf=0.0)
        s = U
        gu = g / (s * (1 - s))
        return f, gu

    def evaluate_big(U, chunk=256):
        fs, gs = [], []
        for i in range(0, U.shape[0], chunk):
            f, g = evaluate(U[i:i + chunk])
            fs.append(f)
            gs.append(g)
        return np.concatenate(fs), np.concatenate(gs)

    X0 = np.asarray(ctx.transplant_all(), dtype=np.float64)
    n = X0.shape[0]
    if n == 0:
        X0 = np.asarray(ctx.to_x(np.zeros((64, dim))), dtype=np.float64)
        n = 64
    pad = (-n) % 64
    if pad:
        X0 = np.concatenate([X0, X0[:pad]], axis=0)
    U0 = to_u(X0)

    f0, g0 = evaluate_big(U0)
    order = np.argsort(f0)
    k1 = min(192, (len(order) // 64) * 64)
    k1 = max(k1, 64)
    idx = order[:k1]
    U = U0[idx].copy()
    f = f0[idx].copy()
    gu = g0[idx].copy()

    lr0 = np.where(tmask, 3e-5, 0.03)
    lr1 = np.where(tmask, 3e-6, 0.002)

    m = np.zeros_like(U)
    v = np.zeros_like(U)
    b1, b2 = 0.9, 0.999
    t0 = ctx.elapsed()
    total = max(ctx.remaining(), 1.0)
    cut_done = False
    t = 0
    while True:
        t += 1
        frac = min(1.0, (ctx.elapsed() - t0) / total)
        if (not cut_done) and frac > 0.55 and U.shape[0] > 64:
            keep = np.argsort(f)[:64]
            U, m, v, gu, f = U[keep], m[keep], v[keep], gu[keep], f[keep]
            cut_done = True
        lr = lr0 * (1 - frac) + lr1 * frac
        m = b1 * m + (1 - b1) * gu
        v = b2 * v + (1 - b2) * gu * gu
        mh = m / (1 - b1 ** t)
        vh = v / (1 - b2 ** t)
        U = np.clip(U - lr * mh / (np.sqrt(vh) + 1e-12), eps, 1 - eps)
        f, gu = evaluate_big(U)

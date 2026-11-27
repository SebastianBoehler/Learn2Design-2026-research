import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask).astype(bool)
    free = (~tm).astype(float)[None, :]
    ZC = 10.0

    def clipz(z):
        return np.clip(z, -ZC, ZC)

    # ---- initial ranking of all transplants (full fidelity, one pass) ----
    X0 = np.asarray(ctx.transplant_all())
    eps = 1e-6
    span = (np.asarray(ctx.ub) - np.asarray(ctx.lb))[None, :]
    X0 = np.clip(X0, np.asarray(ctx.lb)[None, :] + eps * span,
                 np.asarray(ctx.ub)[None, :] - eps * span)
    Z0 = clipz(np.asarray(ctx.to_z(X0)))
    n0 = Z0.shape[0]
    pad = (-n0) % 64
    if pad:
        Z0p = np.concatenate([Z0, Z0[:pad]], axis=0)
    else:
        Z0p = Z0
    ms = []
    for i in range(0, Z0p.shape[0], 64):
        m, _ = ctx.eval_z(Z0p[i:i + 64])
        ms.append(np.asarray(m))
    ms = np.nan_to_num(np.concatenate(ms)[:n0], nan=1e6, posinf=1e6)
    order = np.argsort(ms)
    P = 128
    idx = order[:P]
    if len(idx) < P:
        idx = np.concatenate([idx, rng.choice(idx, P - len(idx))])
    z = Z0[idx].copy()
    m_ = np.zeros_like(z)
    v_ = np.zeros_like(z)
    lrj = np.exp(rng.normal(0, 0.3, size=(P, 1)))
    budget = float(ctx.budget)
    t0 = ctx.elapsed()
    s = 0
    K = 40
    nq = P // 4
    while True:
        s += 1
        f, g = ctx.eval_z(z)
        f = np.nan_to_num(np.asarray(f), nan=1e6, posinf=1e6)
        g = np.nan_to_num(np.asarray(g)) * free
        m_, v_, d = ctx.adam(m_, v_, g, s)
        frac = min(1.0, max(0.0, ctx.elapsed() / budget))
        lr = 0.2 * (1 - frac) + 0.02 * frac
        z = clipz(z - lr * lrj * np.asarray(d) * free)
        if s % K == 0:
            o = np.argsort(f)
            top = o[:nq]
            bot = o[-nq:]
            src = rng.choice(top, nq)
            sigma = 0.15 * (1 - frac) + 0.02
            noise = rng.normal(0, sigma, size=(nq, dim)) * free
            z[bot] = clipz(z[src] + noise)
            m_[bot] = m_[src]
            v_[bot] = v_[src]
            lrj[bot] = lrj[src] * np.exp(rng.normal(0, 0.2, size=(nq, 1)))
            lrj = np.clip(lrj, 0.3, 3.0)

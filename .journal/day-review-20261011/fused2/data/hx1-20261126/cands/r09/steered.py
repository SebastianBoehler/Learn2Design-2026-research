import numpy as np


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    margin = 0.002
    T0 = ctx.elapsed()
    total = max(ctx.budget - T0, 1.0)

    X0 = np.asarray(ctx.transplant_all(), float)
    n0 = X0.shape[0]
    try:
        ls = np.array([e["loss"] for e in ctx.library], float)
        if len(ls) != n0:
            ls = np.zeros(n0)
    except Exception:
        ls = np.zeros(n0)
    order = np.argsort(ls)
    X0 = X0[order]
    n_rows = 1024
    if n0 >= n_rows:
        idx = np.arange(n_rows)
        jitter = np.zeros(n_rows, bool)
    else:
        extra = rng.integers(0, max(1, min(n0, 300)), n_rows - n0)
        idx = np.concatenate([np.arange(n0), extra])
        jitter = np.concatenate([np.zeros(n0, bool), np.ones(n_rows - n0, bool)])
    X = X0[idx].copy()
    X = np.clip(X, lb + margin, ub - margin)

    # reshaped chart for tunings
    nearest = np.round(X / 180.0) * 180.0
    nearest = np.clip(nearest, lb + margin, ub - margin)
    near = np.abs(X - nearest) < 2.0
    anchor = np.where(near, nearest, X)
    W = np.where(near, 0.01, 0.3)
    umax = np.arcsinh(span.max() / 0.01) + 1.0

    Z = np.log(np.clip((X - lb) / span, 1e-9, 1 - 1e-9) /
               np.clip(1 - (X - lb) / span, 1e-9, 1))
    U = np.arcsinh((X - anchor) / W)
    kick = rng.normal(0, 1.5, U.shape)
    U = np.where(jitter[:, None] & near, U + kick, U)
    U = np.clip(U, -umax, umax)
    P = np.where(tm[None, :], U, Z)

    def build(P, anchor, W):
        sig = 1.0 / (1.0 + np.exp(-np.clip(P, -30, 30)))
        Xn = lb + span * sig
        Xt = np.clip(anchor + W * np.sinh(np.clip(P, -umax, umax)),
                     lb + margin, ub - margin)
        return np.where(tm[None, :], Xt, Xn)

    def grad_p(Xb, g, P, anchor, W):
        sg = np.clip((Xb - lb) / span, 1e-12, 1)
        sg = sg * (1 - np.clip((Xb - lb) / span, 0, 1 - 1e-12))
        gx = g / (span * np.maximum(sg, 1e-12))
        raw = anchor + W * np.sinh(np.clip(P, -umax, umax))
        inside = (raw > lb + margin) & (raw < ub - margin)
        gu = gx * W * np.cosh(np.clip(P, -umax, umax)) * inside
        return np.where(tm[None, :], gu, g)

    lrscale = np.where(tm, 1.5, 1.0)

    def run(P, anchor, W, t_end, lr0, lr1):
        n = P.shape[0]
        m = np.zeros_like(P)
        v = np.zeros_like(P)
        best = np.full(n, np.inf)
        s = 0
        t_start = ctx.elapsed()
        while ctx.elapsed() < t_end:
            s += 1
            frac = min(1.0, (ctx.elapsed() - t_start) / max(t_end - t_start, 1e-6))
            lr = lr0 + (lr1 - lr0) * frac
            Xb = build(P, anchor, W)
            f, g = ctx.eval_x(Xb)
            f = np.asarray(f, float)
            g = np.nan_to_num(np.asarray(g, float))
            best = np.minimum(best, np.where(np.isfinite(f), f, np.inf))
            gp = grad_p(Xb, g, P, anchor, W)
            m, v, d = ctx.adam(m, v, gp, s)
            P = P - lr * lrscale[None, :] * np.nan_to_num(d)
            P = np.where(tm[None, :], np.clip(P, -umax, umax), np.clip(P, -12, 12))
        return P, best

    def keep(P, anchor, W, best, k):
        sel = np.argsort(best)[:k]
        return P[sel], anchor[sel], W[sel]

    # stage 1
    P, best = run(P, anchor, W, T0 + 0.55 * total, 0.2, 0.12)
    P, anchor, W = keep(P, anchor, W, best, 256)
    # stage 2
    P, best = run(P, anchor, W, T0 + 0.75 * total, 0.15, 0.08)
    P, anchor, W = keep(P, anchor, W, best, 64)
    # stage 3
    P, best = run(P, anchor, W, T0 + 0.97 * total, 0.1, 0.02)
    # tail: keep refining the best rows until budget ends
    while True:
        P, best = run(P, anchor, W, ctx.elapsed() + 60.0, 0.03, 0.01)

import numpy as np

def search(ctx):
    T0 = ctx.remaining()
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    rng = ctx.rng
    tm = np.asarray(ctx.tuning_mask, bool)
    s = 0.02
    span = ub - lb

    T = np.asarray(ctx.transplant_all(), float)
    n = len(T)
    if n >= 64:
        idx = rng.permutation(n)[:min(n, 768)]
        idx = idx[:(len(idx) // 64) * 64]
    else:
        idx = rng.integers(0, n, 64)
    X0 = np.clip(np.asarray(ctx.resonate(T[idx]), float), lb, ub)
    N = len(X0)

    r = X0[:, tm].copy()
    lo_u = np.arcsinh((lb[tm] - r) / s)
    hi_u = np.arcsinh((ub[tm] - r) / s)
    U = np.zeros_like(r)
    Zn = ctx.to_z(X0)
    Zn = np.asarray(Zn, float)
    nt = ~tm
    Zo = Zn[:, nt].copy()

    P = np.concatenate([Zo, U], axis=1)  # params
    no = Zo.shape[1]
    m = np.zeros_like(P); v = np.zeros_like(P)
    runmin = np.full(N, 1e9)

    def to_z_full(P_, r_):
        Zo_ = P_[:, :no]; U_ = P_[:, no:]
        xt = np.clip(r_ + s * np.sinh(U_), lb[tm], ub[tm])
        t = np.clip((xt - lb[tm]) / span[tm], 1e-6, 1 - 1e-6)
        Z = np.zeros((len(P_), ctx.dim))
        Z[:, nt] = Zo_
        Z[:, tm] = np.log(t / (1 - t))
        return Z, t

    rungs = [(0.18, 0.25), (0.40, None), (0.65, None), (None, None)]
    sizes = [N, max(64, ((N // 4) // 64) * 64), 128, 64]
    step = 0
    ri = 0
    while True:
        frac_end = rungs[ri][0]
        while True:
            frac = 1.0 - ctx.remaining() / T0
            if frac_end is not None and frac >= frac_end:
                break
            step += 1
            Z, t = to_z_full(P, r)
            f, g = ctx.eval_z(Z)
            f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
            g = np.nan_to_num(np.asarray(g, float))
            runmin = np.minimum(runmin, f)
            dxdz = span[tm] * t * (1 - t)
            gx = g[:, tm] / dxdz
            gu = gx * s * np.cosh(P[:, no:])
            G = np.concatenate([g[:, nt], gu], axis=1)
            m, v, d = ctx.adam(m, v, G, step)
            lr = max(0.03, 0.2 - 0.17 * min(1.0, frac))
            step_scale = np.ones(P.shape[1]); step_scale[no:] = 2.0
            P = P - lr * d * step_scale
            P[:, no:] = np.clip(P[:, no:], lo_u, hi_u)
        # halve
        ri += 1
        k = sizes[ri]
        order = np.argsort(runmin)[:k]
        P = P[order]; m = m[order]; v = v[order]
        r = r[order]; lo_u = lo_u[order]; hi_u = hi_u[order]
        runmin = runmin[order]
        ctx.log("rung", ri, "kept", k, "best", float(runmin.min()))
        if ri == len(rungs) - 1:
            frac_end = None
            rungs[ri] = (None, None)

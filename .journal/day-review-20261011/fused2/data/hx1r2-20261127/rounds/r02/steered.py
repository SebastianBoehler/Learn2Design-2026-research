import numpy as np

def search(ctx):
    dim = ctx.dim
    kinds = list(ctx.kinds)
    tm = np.array([k == "tuning" for k in kinds], dtype=bool)
    try:
        tmm = np.asarray(ctx.tuning_mask, dtype=bool)
        if tmm.shape == tm.shape and tmm.any():
            tm = tmm
    except Exception:
        pass
    free = ~tm
    ZB = 14.0
    use_lo = [True]

    def pad(Z):
        n = Z.shape[0]
        r = (-n) % 64
        if r:
            Z = np.concatenate([Z, np.repeat(Z[:1], r, axis=0)], axis=0)
        return Z, n

    def ev(Z, lo):
        Zp, n = pad(Z)
        if lo and use_lo[0]:
            try:
                f, g = ctx.eval_z_lowfi(Zp, 10)
            except Exception:
                use_lo[0] = False
                f, g = ctx.eval_z(Zp)
        else:
            f, g = ctx.eval_z(Zp)
        return np.asarray(f)[:n], np.asarray(g)[:n]

    def lock(Z, signs):
        Z = Z.copy()
        Z[:, free] = np.clip(Z[:, free], -8, 8)
        Z[:, tm] = signs[None, :] * ZB
        return Z

    # population: resonance-snapped transplants
    X = np.asarray(ctx.transplant_all())
    Xr = np.asarray(ctx.resonate(X))
    Z0 = np.clip(np.asarray(ctx.to_z(Xr)), -ZB, ZB)
    signs = np.where(np.median(Z0[:, tm], axis=0) >= 0, 1.0, -1.0) if tm.any() else np.ones(0)
    sg_rows = np.where(Z0[:, tm] >= 0, 1.0, -1.0) if tm.any() else None
    Z = Z0.copy()
    Z[:, free] = np.clip(Z[:, free], -8, 8)
    if tm.any():
        Z[:, tm] = sg_rows * ZB
    if Z.shape[0] > 1024:
        Z = Z[:1024]
    # pad population with jittered copies to at least 256
    while Z.shape[0] < 256:
        k = min(Z.shape[0], 256 - Z.shape[0])
        J = Z[:k].copy()
        J[:, free] += ctx.rng.normal(0, 0.5, size=(k, int(free.sum())))
        J[:, free] = np.clip(J[:, free], -8, 8)
        Z = np.concatenate([Z, J], axis=0)

    # first low-fidelity call builds the coarse engine
    ev(Z[:64], True)
    T0 = ctx.elapsed()
    T = max(ctx.remaining() - 25.0, 30.0)
    t_start = ctx.elapsed()

    def prog():
        return min(1.0, (ctx.elapsed() - t_start) / T)

    def run_stage(Z, lo, end_frac, keep_fn):
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        s = 0
        f = None
        while prog() < end_frac:
            s += 1
            f, g = ev(Z, lo)
            g = np.where(np.isfinite(g), g, 0.0)
            g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            lr = 0.2 - 0.18 * prog()
            Z = Z - lr * d
            Z[:, free] = np.clip(Z[:, free], -8, 8)
        if f is None:
            f, _ = ev(Z, lo)
        f = np.where(np.isfinite(f), f, 1e9)
        idx = np.argsort(f)[:keep_fn(Z.shape[0])]
        return Z[idx]

    Z = run_stage(Z, True, 0.22, lambda n: max(64, min(256, n // 4)))
    Z = run_stage(Z, True, 0.38, lambda n: 64)
    # full-grid rerank of the 64 survivors, then refinement
    Z = run_stage(Z, False, 0.70, lambda n: 16)
    # refill to 64 with jittered clones of the elite
    reps = int(np.ceil(64 / Z.shape[0]))
    Zc = np.concatenate([Z] * reps, axis=0)[:64].copy()
    Zc[16:, free] += ctx.rng.normal(0, 0.15, size=(48, int(free.sum())))
    Zc[:, free] = np.clip(Zc[:, free], -8, 8)
    Z = Zc
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    s = 0
    while True:
        s += 1
        f, g = ev(Z, False)
        g = np.where(np.isfinite(g), g, 0.0)
        g[:, tm] = 0.0
        m, v, d = ctx.adam(m, v, g, s)
        lr = max(0.02, 0.1 - 0.08 * min(1.0, (prog() - 0.70) / 0.30))
        Z = Z - lr * d
        Z[:, free] = np.clip(Z[:, free], -8, 8)

import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span
    D = ctx.dim

    cid = {}
    comp = np.zeros(D, int)
    for j, k in enumerate(ctx.keys):
        comp[j] = cid.setdefault(str(k).split("|")[0], len(cid))
    nc = len(cid)

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    dd = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (dd < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)
    seen, keep = set(), []
    for i in range(X0.shape[0]):
        kk = np.round(X0[i], 3).tobytes()
        if kk in seen:
            continue
        seen.add(kk)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]

    # modest top-up: resonated donors (tuning signs kept)
    try:
        XR = np.asarray(ctx.resonate(XU[rng.integers(0, nU, 128)].copy()), float)
        XR = np.clip(XR, lo, hi)
        XS = np.concatenate([XU, XR], 0)
    except Exception:
        XS = XU
    r = (-XS.shape[0]) % 64
    if r:
        XS = np.concatenate([XS, XS[np.arange(r) % XS.shape[0]]], 0)

    z = np.clip(np.nan_to_num(np.asarray(ctx.to_z(XS), float)), -14, 14)
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)
    bestlow = np.full(z.shape[0], 1e9)

    use_low = True
    tc = ctx.elapsed()
    try:
        ctx.eval_z_lowfi(z[:64], 10)
        ctx.log("lowfi compile seconds", round(ctx.elapsed() - tc, 1))
    except Exception:
        use_low = False

    def frac():
        return (ctx.elapsed() - T0) / total

    def lr_now():
        f = min(1.0, frac())
        return 0.2 * (1 - f) + 0.02 * f

    def step_rows(lowfi):
        nonlocal z, m, v, s, best, bestlow
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if lowfi:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        bestlow = np.minimum(bestlow, f)
        if not lowfi:
            best = np.minimum(best, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = np.clip(z - lr_now() * np.asarray(dr), -14, 14)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow = z[o], m[o], v[o], best[o], bestlow[o]

    # probe on all rows (rep2 schedule: no early cuts)
    while frac() < 0.30:
        step_rows(use_low)
    cut(192, bestlow)
    ctx.log("probe done", float(bestlow.min()), round(frac(), 2))

    while frac() < 0.38:
        step_rows(use_low)
    cut(64, bestlow)
    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64 full", float(best.min()), round(frac(), 2))

    tail = max(30.0, 0.06 * total)
    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        late = ctx.remaining() < tail
        step_rows(use_low and (not late) and (k % 24 != 0))
        if (not late) and ctx.elapsed() - last > total / 6.0 and ctx.remaining() > 2 * tail:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad[:8]] = z[tp[:8]] + 0.1 * rng.standard_normal((8, D))
            ia = rng.choice(tp, 8)
            ib = rng.choice(tp, 8)
            msk = rng.random((8, nc)) < 0.5
            z[bad[8:]] = np.where(msk[:, comp], z[ia], z[ib])
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

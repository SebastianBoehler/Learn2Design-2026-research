import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    span = ub - lb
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
    N0 = X0.shape[0]
    d0 = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d0 < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        kk = np.round(X0[i], 3).tobytes()
        if kk in seen:
            continue
        seen.add(kk)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        XU = np.concatenate([XU, XU[np.arange(r) % nU]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    if r:
        z[nU:] += 0.05 * rng.standard_normal((r, D))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    bz = z.copy()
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
        nonlocal z, m, v, s, best, bestlow, bz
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
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            imp = f < best
            bz[imp] = z[imp]
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow, bz
        if z.shape[0] <= k:
            return
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow, bz = z[o], m[o], v[o], best[o], bestlow[o], bz[o]

    rungs = [(0.10, 640), (0.17, 320), (0.23, 128)]
    for tf, k in rungs:
        n = 0
        while frac() < tf or n < 6:
            step_rows(use_low)
            n += 1
            if frac() > tf + 0.08:
                break
        cut(k, bestlow)
        ctx.log("rung", k, float(bestlow.min()), round(frac(), 2))

    n = 0
    while frac() < 0.28 or n < 6:
        step_rows(use_low)
        n += 1
        if frac() > 0.36:
            break
    cut(64, bestlow)
    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64 full", float(best.min()), round(frac(), 2))

    tail = max(30.0, 0.05 * total)
    period = total / 8.0
    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        late = ctx.remaining() < tail
        step_rows(use_low and (not late) and (k % 24 != 0))
        if (not late) and ctx.elapsed() - last > period and ctx.remaining() > 2 * tail:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            sig = 0.08 * (1 - min(1.0, frac())) + 0.03
            # clones of leaders: keep Adam moments (warm start)
            z[bad[:8]] = bz[tp[:8]] + sig * rng.standard_normal((8, D))
            m[bad[:8]] = m[tp[:8]]
            v[bad[:8]] = v[tp[:8]]
            # component-level crossover children: fresh moments
            ia = rng.choice(tp, 8)
            ib = rng.choice(tp, 8)
            msk = rng.random((8, nc)) < 0.5
            z[bad[8:]] = np.where(msk[:, comp], bz[ia], bz[ib])
            m[bad[8:]] = 0.0
            v[bad[8:]] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            bz[bad] = z[bad]
            ctx.log("refresh", float(best.min()))

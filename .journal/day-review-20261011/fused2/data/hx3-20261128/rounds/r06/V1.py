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
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow, bz = z[o], m[o], v[o], best[o], bestlow[o], bz[o]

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

    tail = max(30.0, 0.05 * total)
    period = total / 6.0
    last = ctx.elapsed()
    k = 0
    swarm_done = False
    while True:
        k += 1
        late = ctx.remaining() < tail
        if late and not swarm_done and z.shape[0] >= 64:
            swarm_done = True
            o = np.argsort(best)
            tp, bad = o[:16], o[16:]
            par = tp[np.arange(len(bad)) % 16]
            sig = np.array([0.02, 0.05, 0.1])[np.arange(len(bad)) % 3]
            z[bad] = bz[par] + sig[:, None] * rng.standard_normal((len(bad), D))
            v[bad] = v[par]
            m[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            bz[bad] = z[bad]
            ctx.log("tail swarm", float(best.min()))
        step_rows(use_low and (not late) and (k % 24 != 0))
        if (not late) and ctx.elapsed() - last > period and ctx.remaining() > 2 * tail:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad[:8]] = bz[tp[:8]] + 0.1 * rng.standard_normal((8, D))
            par = np.empty(16, int)
            par[:8] = tp[:8]
            ia = rng.choice(tp, 8)
            ib = rng.choice(tp, 8)
            msk = rng.random((8, nc)) < 0.5
            z[bad[8:]] = np.where(msk[:, comp], bz[ia], bz[ib])
            par[8:] = ia
            v[bad] = v[par]
            m[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            bz[bad] = z[bad]
            ctx.log("refresh", float(best.min()))

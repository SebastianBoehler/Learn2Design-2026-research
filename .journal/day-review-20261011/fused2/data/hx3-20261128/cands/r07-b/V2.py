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

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        XU = np.concatenate([XU, XU[np.arange(r) % nU]], 0)

    # component blocks
    comps = [str(k).split("|")[0] for k in ctx.keys]
    uc = {}
    cid = np.array([uc.setdefault(c, len(uc)) for c in comps])
    nc = len(uc)

    def crossover(zp, n):
        P = zp.shape[0]
        a = rng.integers(0, P, n)
        b = rng.integers(0, P, n)
        p = rng.uniform(0.25, 0.75, n)
        cm = rng.random((n, nc)) < p[:, None]
        mask = cm[:, cid]
        return np.where(mask, zp[a], zp[b])

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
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

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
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
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow
        k = min(k, z.shape[0])
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow = z[o], m[o], v[o], best[o], bestlow[o]

    # phase A: short probe of every transplant
    for _ in range(12):
        if ctx.elapsed() > T0 + 0.12 * total:
            break
        step_rows(use_low)
    cut(256, bestlow)
    ctx.log("phase A", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    # phase B: add crossover children of the best parents
    o = np.argsort(bestlow)[:48]
    child = crossover(z[o], 256)
    z = np.concatenate([z, child], 0)
    m = np.concatenate([m, np.zeros_like(child)], 0)
    v = np.concatenate([v, np.zeros_like(child)], 0)
    best = np.concatenate([best, np.full(256, 1e9)])
    bestlow = np.concatenate([bestlow, np.full(256, 1e9)])
    for _ in range(25):
        if ctx.elapsed() > T0 + 0.30 * total:
            break
        step_rows(use_low)
    nch = int(np.sum(np.argsort(bestlow)[:192] >= z.shape[0] - 256))
    cut(192, bestlow)
    ctx.log("phase B cut 192", float(bestlow.min()), "children kept", nch,
            "t", round(ctx.elapsed() - T0, 1))

    for _ in range(60):
        if ctx.elapsed() > T0 + 0.38 * total:
            break
        step_rows(use_low)
    cut(64, bestlow)
    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(use_low and (k % 24 != 0) and ctx.remaining() > 30.0)
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = crossover(z[o[:24]], 16)
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

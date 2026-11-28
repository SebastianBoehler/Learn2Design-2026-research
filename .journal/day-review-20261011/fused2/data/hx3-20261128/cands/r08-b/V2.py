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

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    n = z.shape[0]
    best = np.full(n, 1e9)
    bestlow = np.full(n, 1e9)
    lrmul = np.ones((n, 1))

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

    def step_rows(lowfi, freeze=False):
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
        if freeze:
            g[:, tm] = 0.0
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * lrmul * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow, lrmul
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow, lrmul = z[o], m[o], v[o], best[o], bestlow[o], lrmul[o]

    def clones(src_idx, count):
        # tuning-exact clones: noise on non-tuning coordinates only
        idx = np.asarray(src_idx)[np.arange(count) % len(src_idx)]
        zc = z[idx].copy()
        noise = 0.25 * rng.standard_normal(zc.shape)
        noise[:, tm] = 0.0
        return zc + noise, idx

    # stage 1: lock-frozen probe with staged halving
    k1 = 0
    while ctx.elapsed() < T0 + 0.24 * total and k1 < 30:
        k1 += 1
        step_rows(use_low, freeze=True)
        if k1 == 12 and z.shape[0] > 512:
            cut(512, bestlow)
    cut(192, bestlow)
    ctx.log("probe done", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    # stage 2: release tunings, low-fi descent on 192 rows
    for _ in range(60):
        if ctx.elapsed() > T0 + 0.36 * total:
            break
        step_rows(use_low)
    cut(64, bestlow)

    # stage 3: add jittered clones of the top 32 (128 rows total)
    zc, idx = clones(np.arange(32), 64)
    z = np.concatenate([z, zc], 0)
    m = np.concatenate([m, np.zeros_like(zc)], 0)
    v = np.concatenate([v, np.zeros_like(zc)], 0)
    best = np.concatenate([best, np.full(64, 1e9)])
    bestlow = np.concatenate([bestlow, np.full(64, 1e9)])
    lrmul = np.concatenate([lrmul, np.exp(rng.uniform(np.log(0.5), np.log(1.5), (64, 1)))], 0)
    best[:] = 1e9
    step_rows(False)
    ctx.log("128 rows, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(use_low and (k % 24 != 0) and ctx.remaining() > 30.0)
        if ctx.elapsed() - last > 100.0 * max(1.0, total / 600.0) ** 0.5 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-32:]
            zc, idx = clones(tp, 32)
            z[bad] = zc
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            lrmul[bad] = np.exp(rng.uniform(np.log(0.5), np.log(1.5), (32, 1)))
            ctx.log("refresh", float(best.min()))

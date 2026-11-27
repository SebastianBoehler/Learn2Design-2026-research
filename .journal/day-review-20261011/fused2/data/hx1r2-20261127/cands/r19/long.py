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
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow = z[o], m[o], v[o], best[o], bestlow[o]

    n1 = 0
    for _ in range(30):
        if ctx.elapsed() > T0 + 0.30 * total:
            break
        step_rows(use_low)
        n1 += 1
    cut(192, bestlow)
    ctx.log("probe steps", n1, "best low", float(bestlow.min()))

    for _ in range(40):
        if ctx.elapsed() > T0 + 0.33 * total:
            break
        step_rows(use_low)
    cut(64, bestlow)
    best[:] = 1e9
    step_rows(False)
    ctx.log("long phase starts t", round(ctx.elapsed() - T0, 1), "full merit", float(best.min()))

    last = ctx.elapsed()
    k = 0
    polish = False
    while True:
        k += 1
        if (not polish) and ctx.remaining() < 110.0:
            polish = True
            if use_low:
                fl, _ = ctx.eval_z_lowfi(z, 10)
                ff, _ = ctx.eval_z(z)
                ctx.log("polish start: lowfi min", float(np.min(fl)), "full min", float(np.min(ff)),
                        "best", float(best.min()))
        step_rows(use_low and (not polish) and (k % 32 != 0))
        if (not polish) and ctx.elapsed() - last > 100.0 and ctx.remaining() > 130.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

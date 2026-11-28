import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    dim = lb.shape[0]
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    dd = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (dd < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    keep = np.array(keep)
    XU = X0[keep]
    FM = sn[keep].copy()
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        idx = np.arange(r) % nU
        XU = np.concatenate([XU, XU[idx]], 0)
        FM = np.concatenate([FM, FM[idx]], 0)

    z = np.clip(np.nan_to_num(np.asarray(ctx.to_z(XU), float)), -15, 15)
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)
    bestlow = np.full(z.shape[0], 1e9)
    tscale = 1.0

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
        g = np.where(FM, 0.0, g)
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        dr = np.array(dr, float)
        if tscale != 1.0:
            dr[:, tm] *= tscale
        z = np.clip(z - lr_now() * dr, -15, 15)
        return f

    def apply_idx(o):
        nonlocal z, m, v, best, bestlow, FM
        z, m, v, best, bestlow, FM = z[o], m[o], v[o], best[o], bestlow[o], FM[o]

    def cut(k, key):
        apply_idx(np.argsort(key)[:k])

    def cut_div(k, key, thr=0.05):
        order = np.argsort(key)
        ntm = ~tm
        chosen, skipped = [], []
        for i in order:
            if len(chosen) >= k:
                break
            ok = True
            for j in chosen:
                if np.mean(np.abs(z[i, ntm] - z[j, ntm])) < thr:
                    ok = False
                    break
            (chosen if ok else skipped).append(i)
        if len(chosen) < k:
            chosen += skipped[:k - len(chosen)]
        apply_idx(np.array(chosen[:k]))

    # stage 1: probe with locked tunings frozen
    n = 0
    while n < 8 or ctx.elapsed() < T0 + 0.20 * total:
        if ctx.elapsed() > T0 + 0.26 * total:
            break
        step_rows(use_low)
        n += 1
    cut(192, bestlow)
    ctx.log("cut 192", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    # stage 2: keep freeze until the cut to 64
    n = 0
    while n < 6 or ctx.elapsed() < T0 + 0.34 * total:
        if ctx.elapsed() > T0 + 0.38 * total:
            break
        step_rows(use_low)
        n += 1
    cut_div(64, bestlow)
    FM[:] = False
    tscale = 0.3
    best[:] = 1e9
    step_rows(False)
    ctx.log("cut 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(use_low and (k % 24 != 0) and ctx.remaining() > 30.0)
        if ctx.elapsed() - last > 100.0 * total / 600.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            sc = np.where(np.arange(16) % 2 == 0, 0.1, 0.03)[:, None]
            nz = sc * rng.standard_normal((16, dim))
            nz[:, tm] = 0.0
            z[bad] = np.clip(z[tp] + nz, -15, 15)
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

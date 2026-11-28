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

    rows, donors = [], []
    try:
        for e in ctx.library:
            rows.append(np.asarray(ctx.transplant(e), float))
            donors.append(e.get("topology", "?"))
        X0 = np.array(rows)
    except Exception:
        X0 = np.asarray(ctx.transplant_all(), float).copy()
        donors = [str(i % 37) for i in range(X0.shape[0])]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(X0.shape[0]):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    dn = [donors[i] for i in keep]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        idx = np.arange(r) % nU
        XU = np.concatenate([XU, XU[idx]], 0)
        dn = dn + [dn[i] for i in idx]
    dn = np.array(dn, dtype=object)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    mult = np.ones(z.shape[0])
    s = 0
    best = np.full(z.shape[0], 1e9)
    bestlow = np.full(z.shape[0], 1e9)

    use_low = True
    try:
        ctx.eval_z_lowfi(z[:64], 10)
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
        if not lowfi:
            best = np.minimum(best, f)
        bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * mult[:, None] * np.asarray(dr)
        z = np.clip(z, -30, 30)
        return f

    def cut(k, key, cap):
        nonlocal z, m, v, best, bestlow, mult, dn
        o = np.argsort(key)
        cnt = {}
        sel = []
        for i in o:
            c = cnt.get(dn[i], 0)
            if c < cap:
                sel.append(i)
                cnt[dn[i]] = c + 1
            if len(sel) >= k:
                break
        if len(sel) < k:
            ss = set(sel)
            for i in o:
                if i not in ss:
                    sel.append(i)
                if len(sel) >= k:
                    break
        o = np.array(sel[:k])
        z, m, v, best, bestlow, mult, dn = z[o], m[o], v[o], best[o], bestlow[o], mult[o], dn[o]

    # screen: few steps on every row
    for _ in range(12):
        if ctx.elapsed() > T0 + 0.14 * total:
            break
        step_rows(use_low)
    cut(192, bestlow, 8)
    ctx.log("screen done", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    mult = rng.choice([0.5, 1.0, 2.0], size=z.shape[0])
    for _ in range(80):
        if ctx.elapsed() > T0 + 0.30 * total:
            break
        step_rows(use_low)
    cut(64, bestlow, 4)
    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        frac = (ctx.elapsed() - T0) / total
        low = use_low and frac < 0.8 and (k % 16 != 0) and ctx.remaining() > 30.0
        step_rows(low)
        if ctx.elapsed() - last > 0.08 * total and ctx.remaining() > 0.1 * total:
            last = ctx.elapsed()
            key = np.where(best < 1e8, best, bestlow + 1.0)
            o = np.argsort(key)
            n = z.shape[0]
            q = n // 4
            tp, bad = o[:q], o[-q:]
            src = tp[rng.integers(0, q, q)]
            nz = 0.1 * rng.standard_normal((q, z.shape[1]))
            nz[:, tm] = 0.0
            z[bad] = z[src] + nz
            mult[bad] = rng.choice([0.5, 1.0, 2.0], size=q)
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("pbt", float(best.min()))

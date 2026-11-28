import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    span = ub - lb
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span
    D = ctx.dim

    comp = np.zeros(D, int)
    cid = {}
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

    def zof(X):
        return np.clip(np.nan_to_num(np.asarray(ctx.to_z(np.clip(X, lo, hi)), float)), -14, 14)

    def cross(ZA, ZB):
        msk = rng.random((ZA.shape[0], nc)) < 0.5
        return np.where(msk[:, comp], ZA, ZB)

    nx = 768
    ia = rng.integers(0, nU, nx)
    ib = rng.integers(0, nU, nx)
    XA = XU[ia].copy()
    try:
        XA = np.asarray(ctx.resonate(XA), float).copy()
    except Exception:
        pass
    sg = np.where(rng.random(XA.shape) < 0.5, -1.0, 1.0)
    XA[:, tm] = XA[:, tm] * sg[:, tm]
    ZA = zof(XA)
    ZB = zof(XU[ib])
    ZX = cross(ZA, ZB)
    ZX[:, tm] = ZA[:, tm]
    ZU = zof(XU)
    if ZU.shape[0] > 1024:
        ZU = ZU[rng.choice(ZU.shape[0], 1024, replace=False)]
    z = np.concatenate([ZU, ZX], 0)
    if z.shape[0] > 1536:
        z = z[:1536]
    r = (-z.shape[0]) % 64
    if r:
        z = np.concatenate([z, z[rng.integers(0, z.shape[0], r)]], 0)

    m = np.zeros_like(z)
    v = np.zeros_like(z)
    best = np.full(z.shape[0], 1e9)
    bestlow = np.full(z.shape[0], 1e9)
    s = 0

    use_low = True
    try:
        ctx.eval_z_lowfi(z[:64], 10)
    except Exception:
        use_low = False

    def frac():
        return (ctx.elapsed() - T0) / total

    def lr_now():
        f = min(1.0, frac())
        return 0.2 * (1 - f) + 0.02 * f

    def step(lowfi):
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

    def select(key, k, thr=0.05):
        o = np.argsort(key)
        Zc = np.clip(z, -6, 6)
        chosen = []
        rest = []
        for i in o:
            if len(chosen) >= k:
                break
            if chosen:
                d = np.sqrt(np.mean((Zc[chosen] - Zc[i]) ** 2, axis=1))
                if d.min() < thr:
                    rest.append(i)
                    continue
            chosen.append(i)
        for i in rest:
            if len(chosen) >= k:
                break
            chosen.append(i)
        return np.array(chosen[:k])

    def cut_idx(o):
        nonlocal z, m, v, best, bestlow
        z, m, v, best, bestlow = z[o], m[o], v[o], best[o], bestlow[o]

    def pad64():
        nonlocal z, m, v, best, bestlow
        r = (-z.shape[0]) % 64
        if r:
            ix = np.arange(r) % z.shape[0]
            z = np.concatenate([z, z[ix]])
            m = np.concatenate([m, m[ix] * 0])
            v = np.concatenate([v, v[ix] * 0])
            best = np.concatenate([best, best[ix]])
            bestlow = np.concatenate([bestlow, bestlow[ix]])

    for tend, k in [(0.10, 384), (0.20, 160), (0.30, None)]:
        while frac() < tend:
            step(use_low)
        if k:
            cut_idx(select(bestlow, k))
            pad64()
        ctx.log("stage", tend, float(bestlow.min()), z.shape[0])

    # light recombination refill of the worst 32 rows
    o = np.argsort(bestlow)
    top, bad = o[:32], o[-32:]
    z[bad] = np.clip(cross(z[rng.choice(top, 32)], z[rng.choice(top, 32)])
                     + 0.05 * rng.standard_normal((32, D)), -14, 14)
    m[bad] = 0
    v[bad] = 0
    bestlow[bad] = 1e9
    best[bad] = 1e9
    while frac() < 0.36:
        step(use_low)

    # full-fidelity re-rank of all survivors, then keep 64 distinct
    best[:] = 1e9
    step(False)
    cut_idx(select(best, 64, 0.03))
    pad64()
    ctx.log("final 64 full", float(best.min()), round(frac(), 2))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        late = frac() > 0.65 or ctx.remaining() < 30.0
        step(use_low and not late and (k % 12 != 0))
        if (not late) and ctx.elapsed() - last > total / 6.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            half = 8
            z[bad[:half]] = z[tp[:half]] + 0.1 * rng.standard_normal((half, D))
            z[bad[half:]] = cross(z[rng.choice(tp, 16 - half)], z[rng.choice(tp, 16 - half)])
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

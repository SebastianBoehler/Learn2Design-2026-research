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

    # component groups for crossover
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

    def zof(X):
        return np.clip(np.nan_to_num(np.asarray(ctx.to_z(np.clip(X, lo, hi)), float)), -14, 14)

    def cross(ZA, ZB):
        msk = rng.random((ZA.shape[0], nc)) < 0.5
        return np.where(msk[:, comp], ZA, ZB)

    # extra starts: resonated donors with random tuning signs, crossed with a second donor
    nx = 512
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
    # keep tunings from the resonated parent (resonance is the point)
    ZX[:, tm] = ZA[:, tm]
    z = np.concatenate([zof(XU), ZX], 0)
    z = z[:2048] if z.shape[0] > 2048 else z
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
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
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

    def pad64():
        nonlocal z, m, v, best, bestlow
        r = (-z.shape[0]) % 64
        if r:
            ix = np.arange(r) % z.shape[0]
            z = np.concatenate([z, z[ix]]); m = np.concatenate([m, m[ix] * 0])
            v = np.concatenate([v, v[ix] * 0]); best = np.concatenate([best, best[ix]])
            bestlow = np.concatenate([bestlow, bestlow[ix]])

    stages = [(0.12, 512), (0.22, 192), (0.32, None)]
    for tend, k in stages:
        while frac() < tend:
            step(use_low)
        if k:
            cut(k, bestlow)
            pad64()
        ctx.log("stage", tend, float(bestlow.min()), z.shape[0])

    # recombination refill: worst 64 replaced by crossovers of the top 32
    o = np.argsort(bestlow)
    top, bad = o[:32], o[-64:]
    pa = z[rng.choice(top, 64)]
    pb = z[rng.choice(top, 64)]
    z[bad] = cross(pa, pb) + 0.05 * rng.standard_normal((64, D))
    m[bad] = 0; v[bad] = 0; bestlow[bad] = 1e9; best[bad] = 1e9
    while frac() < 0.40:
        step(use_low)
    cut(64, bestlow)
    best[:] = 1e9
    step(False)
    ctx.log("cut to 64 full", float(best.min()), round(frac(), 2))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        late = frac() > 0.70 or ctx.remaining() < 30.0
        step(use_low and not late and (k % 12 != 0))
        if (not late) and ctx.elapsed() - last > total / 6.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            half = 8
            z[bad[:half]] = z[tp[:half]] + 0.1 * rng.standard_normal((half, D))
            z[bad[half:]] = cross(z[rng.choice(tp, 16 - half)], z[rng.choice(tp, 16 - half)])
            m[bad] = 0.0; v[bad] = 0.0
            best[bad] = 1e9; bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

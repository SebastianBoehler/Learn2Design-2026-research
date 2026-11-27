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
    prior = np.zeros(N0)
    try:
        lib = ctx.library
        if len(lib) == N0:
            prior = np.array([float(e["loss"]) for e in lib])
    except Exception:
        pass

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    keep = np.array(keep)
    XU = X0[keep]
    pr = prior[keep]
    nU = XU.shape[0]
    r = (-nU) % 64
    XP = np.concatenate([XU, XU[np.arange(r) % nU]], 0) if r else XU
    fs = []
    for i in range(0, XP.shape[0], 64):
        f, _ = ctx.eval_x(XP[i:i + 64])
        fs.append(np.asarray(f))
    f0 = np.concatenate(fs)[:nU]
    f0 = np.where(np.isfinite(f0), f0, 1e9)
    ctx.log("initial best merit", float(f0.min()), "unique", nU)

    o1 = np.argsort(f0)
    pick = list(o1[:256])
    taken = set(pick)
    for i in np.argsort(pr):
        if len(pick) >= 384:
            break
        if i not in taken:
            pick.append(i)
            taken.add(i)
    sel = np.array(pick)
    Xs = XU[sel]
    n = Xs.shape[0]
    r = (-n) % 64
    if r:
        Xs = np.concatenate([Xs, Xs[np.arange(r) % n]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(Xs), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step_rows(lowfi=False):
        nonlocal z, m, v, s, best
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
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k):
        nonlocal z, m, v, best
        o = np.argsort(best)[:k]
        z, m, v, best = z[o], m[o], v[o], best[o]

    for _ in range(10):
        if ctx.elapsed() > T0 + 0.18 * total:
            break
        step_rows()
    cut(192)
    ctx.log("probe done", float(best.min()))

    for _ in range(40):
        if ctx.elapsed() > T0 + 0.26 * total:
            break
        step_rows()
    cut(64)
    ctx.log("cut to 64", float(best.min()))

    # build the low-fidelity engine (timed)
    use_low = ctx.remaining() > 300.0
    if use_low:
        tc = ctx.elapsed()
        ctx.eval_z_lowfi(z, 10)
        ctx.log("lowfi compile seconds", round(ctx.elapsed() - tc, 1))
        t1 = ctx.elapsed()
        for _ in range(5):
            ctx.eval_z_lowfi(z, 10)
        tl = (ctx.elapsed() - t1) / 5.0
        t2 = ctx.elapsed()
        ctx.eval_z(z)
        tf = ctx.elapsed() - t2
        ctx.log("step seconds lowfi", round(tl, 3), "full", round(tf, 3))
        if ctx.remaining() < 90.0 or tl > 0.8 * tf:
            use_low = False

    last = ctx.elapsed()
    k = 0
    while True:
        if use_low and ctx.remaining() > 40.0:
            k += 1
            step_rows(lowfi=(k % 16 != 0))
        else:
            step_rows()
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            ctx.log("refresh", float(best.min()))

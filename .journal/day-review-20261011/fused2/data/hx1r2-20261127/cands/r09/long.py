import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    eps = np.where(tm, 2e-7, 1e-4)

    def clipx(X):
        return np.clip(X, lb + eps * span, ub - eps * span)

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = clipx(X0)
    N0 = X0.shape[0]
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
    order = np.argsort(prior[keep])
    top = keep[order[:256]]
    rest = keep[order[256:]]
    if rest.size:
        extra = rng.choice(rest, size=min(128, rest.size), replace=False)
        sel = np.concatenate([top, extra])
    else:
        sel = top
    X0 = X0[sel]
    n = X0.shape[0]
    r = (-n) % 64
    if r:
        X0 = np.concatenate([X0, X0[np.arange(r) % n]], 0)

    dd = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    lockmid = tm[None, :] & (dd < 0.05) & (np.abs(X0) < 359.0)
    flag = rng.random(X0.shape[0]) < 0.5
    fmask = lockmid & flag[:, None]

    z = np.nan_to_num(np.asarray(ctx.to_z(X0), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step_rows():
        nonlocal z, m, v, s, best
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        best = np.minimum(best, f)
        m, v, dr = ctx.adam(m, v, g, s)
        dr = np.asarray(dr)
        dr = np.where(fmask, 0.0, dr)
        z = z - lr_now() * dr
        return f

    def cut(k):
        nonlocal z, m, v, best, fmask, flag
        o = np.argsort(best)[:k]
        z, m, v, best, fmask, flag = z[o], m[o], v[o], best[o], fmask[o], flag[o]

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
    ctx.log("cut to 64", float(best.min()), "frozen rows in top", int(flag.sum()))

    last = ctx.elapsed()
    while True:
        step_rows()
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            # noise must not disturb frozen tunings
            z[bad] = np.where(fmask[tp], z[tp], z[bad])
            fmask[bad] = fmask[tp]
            flag[bad] = flag[tp]
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            ctx.log("refresh", float(best.min()), "frozen rows", int(flag.sum()))

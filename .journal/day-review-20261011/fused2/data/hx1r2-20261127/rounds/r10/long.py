import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    eps_tight = np.where(tm, 2e-7, 1e-6)
    eps_loose = np.where(tm, 2e-7, 1e-4)

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lb + eps_loose * span, ub - eps_loose * span)
    Xraw = np.asarray(ctx.transplant_all(), float).copy()
    Xraw[sn] = X0[sn]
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
    Xr = Xraw[sel]
    n = Xr.shape[0]
    r = (-n) % 64
    if r:
        Xr = np.concatenate([Xr, Xr[np.arange(r) % n]], 0)
    flag = (np.arange(Xr.shape[0]) % 2 == 0)  # True = tight
    lo_t = lb + eps_tight * span
    hi_t = ub - eps_tight * span
    lo_l = lb + eps_loose * span
    hi_l = ub - eps_loose * span
    Xt = np.clip(Xr, lo_t, hi_t)
    Xl = np.clip(Xr, lo_l, hi_l)
    X0 = np.where(flag[:, None], Xt, Xl)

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
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k):
        nonlocal z, m, v, best, flag
        o = np.argsort(best)[:k]
        z, m, v, best, flag = z[o], m[o], v[o], best[o], flag[o]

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
    ctx.log("cut to 64", float(best.min()), "tight rows", int(flag.sum()))

    last = ctx.elapsed()
    while True:
        step_rows()
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            flag[bad] = flag[tp]
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            ctx.log("refresh", float(best.min()), "tight rows", int(flag.sum()))

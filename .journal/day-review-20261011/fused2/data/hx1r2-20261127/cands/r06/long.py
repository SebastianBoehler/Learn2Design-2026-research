import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    rng = ctx.rng

    def clipx(X):
        return np.clip(X, lb + 1e-4 * span, ub - 1e-4 * span)

    X0 = clipx(np.asarray(ctx.transplant_all(), float))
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

    z = np.asarray(ctx.to_z(X0), float)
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
        m, v, d = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(d)
        return f

    for _ in range(10):
        if ctx.elapsed() > T0 + 0.18 * total:
            break
        step_rows()
    o = np.argsort(best)[:192]
    z, m, v, best = z[o], m[o], v[o], best[o]
    ctx.log("probe done", float(best.min()))

    for _ in range(40):
        if ctx.elapsed() > T0 + 0.26 * total:
            break
        step_rows()
    o = np.argsort(best)
    act, res = o[:64], o[64:]
    rz, rm, rv = z[res].copy(), m[res].copy(), v[res].copy()
    z, m, v, best = z[act], m[act], v[act], best[act]
    ptr = 0
    ctx.log("cut to 64", float(best.min()), "reserve", rz.shape[0])

    last = ctx.elapsed()
    while True:
        step_rows()
        if ctx.elapsed() - last > 90.0 and ctx.remaining() > 50.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp = o[:8]
            bad = o[-16:]
            nres = min(8, rz.shape[0] - ptr)
            if nres > 0:
                z[bad[:nres]] = rz[ptr:ptr + nres]
                m[bad[:nres]] = rm[ptr:ptr + nres]
                v[bad[:nres]] = rv[ptr:ptr + nres]
                best[bad[:nres]] = 1e9
                ptr += nres
            rest_b = bad[nres:]
            k = len(rest_b)
            src = tp[np.arange(k) % len(tp)]
            z[rest_b] = z[src] + 0.1 * rng.standard_normal((k, z.shape[1]))
            m[rest_b] = 0.0
            v[rest_b] = 0.0
            best[rest_b] = 1e9
            ctx.log("refresh", float(best.min()), "reserve used", ptr)

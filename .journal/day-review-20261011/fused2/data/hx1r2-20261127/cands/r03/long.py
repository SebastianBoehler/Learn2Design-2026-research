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
    seen, keep = set(), []
    for i in range(X0.shape[0]):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    X0 = X0[keep]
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
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        best = np.minimum(best, f)
        m, v, d = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(d)
        return f

    def cut(k):
        nonlocal z, m, v, best
        o = np.argsort(best)[:k]
        z, m, v, best = z[o], m[o], v[o], best[o]

    # probe on all rows
    for _ in range(15):
        if ctx.elapsed() > T0 + 0.2 * total:
            break
        step_rows()
    cut(192)
    ctx.log("probe done", float(best.min()))

    for _ in range(60):
        if ctx.elapsed() > T0 + 0.3 * total:
            break
        step_rows()
    cut(64)
    ctx.log("cut to 64", float(best.min()))

    # long run with periodic exploit-and-perturb
    last = ctx.elapsed()
    while True:
        f = step_rows()
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            top, bad = o[:16], o[-16:]
            z[bad] = z[top] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            ctx.log("refresh", float(best.min()))

import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    t_end = T0 + total
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)

    def clipx(X):
        return np.clip(X, lb + 1e-4 * span, ub - 1e-4 * span)

    X0 = clipx(np.asarray(ctx.transplant_all(), float))
    # dedupe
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
    fm = None

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step_rows(z, m, v, s):
        s += 1
        outf, outg = [], []
        for i in range(0, z.shape[0], 64):
            f, g = ctx.eval_z(z[i:i + 64])
            outf.append(np.asarray(f))
            outg.append(np.asarray(g))
        f = np.concatenate(outf)
        g = np.nan_to_num(np.concatenate(outg))
        m, v, d = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(d)
        return z, m, v, s, f

    def cut(z, m, v, f, k):
        f = np.where(np.isfinite(f), f, 1e9)
        o = np.argsort(f)[:k]
        return z[o], m[o], v[o]

    # stage A: all rows, 40 steps (time-capped)
    tA = T0 + 0.32 * total
    for _ in range(40):
        if ctx.elapsed() > tA:
            break
        z, m, v, s, fm = step_rows(z, m, v, s)
    k = max(64, (z.shape[0] // 4 // 64) * 64)
    z, m, v = cut(z, m, v, fm, k)
    ctx.log("stage A done", float(np.min(fm)), "rows", z.shape[0])

    # stage B: 1/4 rows, 100 steps (time-capped)
    tB = T0 + 0.58 * total
    for _ in range(100):
        if ctx.elapsed() > tB:
            break
        z, m, v, s, fm = step_rows(z, m, v, s)
    z, m, v = cut(z, m, v, fm, 64)
    ctx.log("stage B done", float(np.min(fm)))

    # stage C: best 48 + 16 snapped variants, then run to the end
    X = np.asarray(ctx.to_x(z), float)
    Xs = X[:16].copy()
    d = np.abs(Xs - 180.0 * np.round(Xs / 180.0))
    snap = tm[None, :] & (d < 3.0)
    Xs[snap] = 180.0 * np.round(Xs[snap] / 180.0)
    Xs = clipx(Xs)
    X = np.concatenate([X[:48], Xs], 0)
    z = np.asarray(ctx.to_z(X), float)
    m = np.concatenate([m[:48], m[:16]], 0)
    v = np.concatenate([v[:48], v[:16]], 0)
    while True:
        z, m, v, s, fm = step_rows(z, m, v, s)

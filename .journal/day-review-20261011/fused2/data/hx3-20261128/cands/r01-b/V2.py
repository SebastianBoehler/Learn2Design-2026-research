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
    FM = sn[keep].copy()          # frozen (locked) tuning mask per row
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        idx = np.arange(r) % nU
        XU = np.concatenate([XU, XU[idx]], 0)
        FM = np.concatenate([FM, FM[idx]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    z = np.clip(z, -15, 15)
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)
    bestlow = np.full(z.shape[0], 1e9)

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
        dr = np.asarray(dr).copy()
        dr[:, tm] *= 0.3
        z = np.clip(z - lr_now() * dr, -15, 15)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow, FM
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow, FM = z[o], m[o], v[o], best[o], bestlow[o], FM[o]

    # first pass: rank all unique transplants on the coarse grid
    z_before = z.copy()
    step_rows(use_low)
    ctx.log("first pass", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    # build mutants and crossovers from the best transplants (locks kept)
    top = np.argsort(bestlow)[:48]
    nm, nc = 256, 64
    newz = np.empty((nm + nc, dim))
    newfm = np.empty((nm + nc, dim), bool)
    ntm = ~tm
    for j in range(nm):
        a = top[j % len(top)]
        zz = z_before[a].copy()
        sel = ntm & (rng.random(dim) < 0.3)
        zz[sel] += 0.7 * rng.standard_normal(int(sel.sum()))
        newz[j] = zz
        newfm[j] = FM[a]
    for j in range(nc):
        a = top[rng.integers(0, len(top))]
        b = top[rng.integers(0, len(top))]
        zz = z_before[b].copy()
        zz[tm] = z_before[a][tm]
        newz[nm + j] = zz
        newfm[nm + j] = FM[a]
    newz = np.clip(newz, -15, 15)
    z = np.concatenate([z, newz], 0)
    FM = np.concatenate([FM, newfm], 0)
    m = np.concatenate([m, np.zeros_like(newz)], 0)
    v = np.concatenate([v, np.zeros_like(newz)], 0)
    best = np.concatenate([best, np.full(nm + nc, 1e9)])
    bestlow = np.concatenate([bestlow, np.full(nm + nc, 1e9)])

    # race everything on the coarse grid with locks frozen
    nstep = 0
    while ctx.elapsed() < T0 + 0.22 * total or nstep < 5:
        if ctx.elapsed() > T0 + 0.30 * total:
            break
        step_rows(use_low)
        nstep += 1
    cut(192, bestlow)
    ctx.log("cut 192", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))

    while ctx.elapsed() < T0 + 0.34 * total:
        step_rows(use_low)
    cut(64, bestlow)
    best[:] = 1e9
    FM[:] = False                       # release the freeze at commit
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
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, dim))
            z[bad] = np.clip(z[bad], -15, 15)
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

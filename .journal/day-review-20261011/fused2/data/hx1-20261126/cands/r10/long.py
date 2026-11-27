import numpy as np
import time


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    eps = 1e-6 * (ub - lb)
    rng = ctx.rng

    def ev(z):
        n = z.shape[0]
        p = (-n) % 64
        zz = np.vstack([z, np.repeat(z[-1:], p, axis=0)]) if p else z
        f, g = ctx.eval_z(zz)
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f[:n], g[:n]

    def to_z(X):
        return np.asarray(ctx.to_z(np.clip(X, lb + eps, ub - eps)), float)

    def to_x(Z):
        return np.asarray(ctx.to_x(Z), float)

    X = np.asarray(ctx.transplant_all(), float)
    n_all = len(X)
    sel = np.arange(n_all)
    try:
        lib = ctx.library
        if len(lib) == n_all:
            dl = np.array([float(e["loss"]) for e in lib])
            order = np.argsort(dl)
            top = order[:384]
            rest = order[384:]
            if len(rest) > 0:
                extra = rng.choice(rest, size=min(64, len(rest)), replace=False)
                sel = np.concatenate([top, extra])
            else:
                sel = top
    except Exception:
        sel = np.arange(n_all)
    X = X[sel]
    Z = to_z(X)
    N = len(Z)

    ev(Z[:64])
    t0 = time.time()
    ev(Z[:64])
    brate = 0.85 / max(time.time() - t0, 1e-3)  # batches of 64 per second

    tscale = np.ones(Z.shape[1])
    tscale[tm] = 0.10

    def snap(Z, f_cur):
        Xs = to_x(Z)
        t = Xs[:, tm]
        r = np.round(t / 180.0) * 180.0
        near = np.abs(t - r) < 5.0
        Xs[:, tm] = np.clip(np.where(near, r, t), lb[tm], ub[tm])
        Zs = to_z(Xs)
        fs, _ = ev(Zs)
        better = fs < f_cur
        Zn = Z.copy()
        Zn[better] = Zs[better]
        return Zn, np.where(better, fs, f_cur)

    def nb(n):
        return (n + 63) // 64

    T = max(ctx.remaining() - 15.0, 60.0)
    # rung ladder: (rows kept at the start of the rung, base steps)
    ladder = [(N, 30), (320, 30), (192, 40), (128, 100)]
    ladder = [(min(r, N), s) for r, s in ladder]
    base_cost = sum(nb(r) * s for r, s in ladder)
    scale = min(2.5, 0.65 * T * brate / max(base_cost, 1))
    rungs = [(r, max(5, int(s * scale))) for r, s in ladder]
    steps_rungs = sum(s for _, s in rungs)
    final_steps = int(max(100, 0.35 * T * brate))
    S = steps_rungs + final_steps
    lr_hi, lr_lo = 0.2, 0.01

    def lr_at(s):
        return lr_hi * (lr_lo / lr_hi) ** (min(s, S) / float(S))

    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    bz = Z.copy()
    bf = np.full(len(Z), np.inf)
    s = 0
    for ri, (rows, nsteps) in enumerate(rungs):
        # drop to this rung's size by best merit
        if len(Z) > rows:
            keep = np.argsort(bf)[:rows]
            Z, m, v, bz, bf = Z[keep], m[keep], v[keep], bz[keep], bf[keep]
        for _ in range(nsteps):
            s += 1
            f, g = ev(Z)
            imp = f < bf
            bf = np.where(imp, f, bf)
            bz[imp] = Z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            Z = Z - lr_at(s) * d * tscale
    # final 64
    keep = np.argsort(bf)[:64]
    Z, m, v, bz, bf = Z[keep], m[keep], v[keep], bz[keep], bf[keep]
    f, _ = ev(Z)
    imp = f < bf
    bf = np.where(imp, f, bf)
    bz[imp] = Z[imp]
    Z = bz.copy()
    f = bf.copy()
    Z, f = snap(Z, f)
    bz, bf = Z.copy(), f.copy()
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    t = 0
    while True:
        t += 1
        f, g = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        m, v, d = ctx.adam(m, v, g, t)
        Z = Z - 0.01 * d * tscale
        bad = f > bf + 0.1
        if bad.any():
            Z[bad] = bz[bad]
            m[bad] = 0.0
            v[bad] = 0.0
        if t % 150 == 0:
            Z, f2 = snap(Z, np.minimum(f, bf))
            imp = f2 < bf
            bf = np.where(imp, f2, bf)
            bz[imp] = Z[imp]

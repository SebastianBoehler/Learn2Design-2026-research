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
    rate = 0.85 * 64.0 / max(time.time() - t0, 1e-3)

    tscale = np.ones(Z.shape[1])
    tscale[tm] = 0.10

    comp = [str(k).split("|")[0] for k in ctx.keys]
    names = sorted(set(comp))
    cidx = np.array([names.index(c) for c in comp])
    ncomp = len(names)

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

    def run(Z, steps, deadline, lr0=0.2, lr1=0.02, revert=None):
        n = len(Z)
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        bz = Z.copy()
        bf = np.full(n, np.inf)
        s = 0
        while s < steps and ctx.elapsed() < deadline:
            s += 1
            f, g = ev(Z)
            imp = f < bf
            bf = np.where(imp, f, bf)
            bz[imp] = Z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            lr = lr0 + (lr1 - lr0) * min(s, steps) / steps
            Z = Z - lr * d * tscale
            if revert is not None:
                bad = f > bf + revert
                if bad.any():
                    Z[bad] = bz[bad]
                    m[bad] = 0.0
                    v[bad] = 0.0
        f, _ = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        return bz, bf

    def nb(n):
        return ((n + 63) // 64) * 64

    T = max(ctx.remaining() - 15.0, 60.0)
    now = ctx.elapsed()
    t1 = 0.25 * T
    steps1 = int(max(8, min(300, t1 * rate / nb(N))))
    Z1, f1 = run(Z, steps1, now + t1 * 1.2)
    k2 = 128 if N >= 128 else 64
    Z2 = Z1[np.argsort(f1)[:k2]]
    now = ctx.elapsed()
    t2 = 0.35 * T
    steps2 = int(max(20, min(600, t2 * rate / nb(k2))))
    Z2, f2 = run(Z2, steps2, now + t2 * 1.2)
    o = np.argsort(f2)
    P = Z2[o[:64]]

    # crossover children by whole components
    nchild = 256
    a = rng.integers(0, len(P), nchild)
    b = rng.integers(0, len(P), nchild)
    pick = rng.random((nchild, ncomp)) < 0.5
    mask = pick[:, cidx]
    C = np.where(mask, P[a], P[b])
    Zc = np.vstack([P, C])
    now = ctx.elapsed()
    t3 = 0.18 * T
    steps3 = int(max(30, min(300, t3 * rate / nb(len(Zc)))))
    Zc, fc = run(Zc, steps3, now + t3 * 1.2, lr0=0.1, lr1=0.02)
    Z3 = Zc[np.argsort(fc)[:64]]
    f3, _ = ev(Z3)
    Z3, f3 = snap(Z3, f3)

    rem = ctx.remaining() - 8.0
    steps4 = int(max(100, rem * rate / 64.0))
    Z3, f3 = run(Z3, steps4, 1e9, lr0=0.08, lr1=0.01, revert=0.2)
    Z3, f3 = snap(Z3, f3)
    while True:
        Z3, f3 = run(Z3, 300, 1e9, lr0=0.01, lr1=0.005, revert=0.05)
        Z3, f3 = snap(Z3, f3)

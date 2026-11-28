import numpy as np
import time


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    eps = 1e-6 * (ub - lb)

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
    Z = to_z(X)
    N = len(Z)

    ev(Z[:64])
    t0 = time.time()
    ev(Z[:64])
    rate = 0.85 * 64.0 / max(time.time() - t0, 1e-3)

    tscale = np.ones(Z.shape[1])
    tscale[tm] = 0.25

    def snap(Z, f_cur):
        Xc = to_x(Z)
        Xs = Xc.copy()
        t = Xs[:, tm]
        r = np.round(t / 180.0) * 180.0
        near = np.abs(t - r) < 5.0
        Xs[:, tm] = np.clip(np.where(near, r, t), lb[tm], ub[tm])
        Zs = to_z(Xs)
        fs, _ = ev(Zs)
        better = fs < f_cur
        Zn = Z.copy()
        Zn[better] = Zs[better]
        return Zn, np.where(better, fs, f_cur), better

    def run(Z, steps, deadline, lr0=0.2, lr1=0.02, revert=None, do_snap=False,
            ts=None):
        ts = tscale if ts is None else ts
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
            if do_snap and s % 40 == 0:
                Zn, fn, b = snap(Z, f)
                if b.any():
                    Z = Zn
                    imp2 = fn < bf
                    bf = np.where(imp2, fn, bf)
                    bz[imp2] = Z[imp2]
                    m[b] = 0.0
                    v[b] = 0.0
                    f = fn
            m, v, d = ctx.adam(m, v, g, s)
            lr = lr0 + (lr1 - lr0) * min(s, steps) / steps
            Z = Z - lr * d * ts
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

    T = max(ctx.remaining() - 15.0, 60.0)
    now = ctx.elapsed()
    t1 = 0.15 * T
    steps1 = int(max(8, min(150, t1 * rate / (((N + 63) // 64) * 64))))
    Z1, f1 = run(Z, steps1, now + t1 * 1.2)
    k2 = max(64, N // 4)
    idx = np.argsort(f1)[:k2]
    Z2 = Z1[idx]
    now = ctx.elapsed()
    t2 = 0.25 * T
    steps2 = int(max(20, min(500, t2 * rate / (((k2 + 63) // 64) * 64))))
    Z2, f2 = run(Z2, steps2, now + t2 * 1.2)
    idx = np.argsort(f2)[:64]
    Z3 = Z2[idx]
    ts3 = np.ones(Z.shape[1])
    ts3[tm] = 0.5
    while True:
        Z3, f3 = run(Z3, 200, 1e9, lr0=0.05, lr1=0.01, revert=0.05,
                     do_snap=True, ts=ts3)
        Z3 = Z3[np.argsort(f3)]

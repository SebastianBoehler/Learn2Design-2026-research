import numpy as np
import time


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)

    def ev(z):
        n = z.shape[0]
        p = (-n) % 64
        zz = np.vstack([z, np.repeat(z[-1:], p, axis=0)]) if p else z
        f, g = ctx.eval_z(zz)
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f[:n], g[:n]

    X = np.asarray(ctx.transplant_all(), float)
    eps = 1e-6 * (ub - lb)
    Z = np.asarray(ctx.to_z(np.clip(X, lb + eps, ub - eps)), float)
    N = len(Z)

    # warm-up / compile, then measure throughput (rows per second)
    ev(Z[:64])
    t0 = time.time()
    ev(Z[:64])
    rate = 64.0 / max(time.time() - t0, 1e-3)
    rate *= 0.85

    tscale = np.ones(Z.shape[1])
    tscale[tm] = 0.25

    def run(Z, steps, deadline, revert=None):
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
            Z = Z - ctx.lr(min(s, steps), steps) * d * tscale
            if revert is not None:
                bad = f > bf + revert
                if bad.any():
                    Z[bad] = bz[bad]
                    m[bad] = 0.0
                    v[bad] = 0.0
        # final value of last Z
        f, _ = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        return bz, bf

    T = max(ctx.remaining() - 15.0, 60.0)
    now = ctx.elapsed()
    # stage 1: all candidates
    t1 = 0.22 * T
    steps1 = int(max(8, min(150, t1 * rate / (((N + 63) // 64) * 64))))
    Z1, f1 = run(Z, steps1, now + t1 * 1.2)
    k2 = max(64, N // 4)
    idx = np.argsort(f1)[:k2]
    Z2 = Z1[idx]
    # stage 2
    now = ctx.elapsed()
    t2 = 0.30 * T
    steps2 = int(max(20, min(500, t2 * rate / (((k2 + 63) // 64) * 64))))
    Z2, f2 = run(Z2, steps2, now + t2 * 1.2)
    k3 = max(64, k2 // 4)
    k3 = min(k3, 128)
    idx = np.argsort(f2)[:k3]
    Z3 = Z2[idx]
    # stage 3: until the end, repeated restarts from the best
    while True:
        Z3, f3 = run(Z3, 400, 1e9, revert=0.1)
        idx = np.argsort(f3)
        Z3 = Z3[idx]

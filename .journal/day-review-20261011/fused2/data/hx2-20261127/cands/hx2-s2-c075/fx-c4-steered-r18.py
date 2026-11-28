import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.nan_to_num(X)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    # drop exact duplicates
    key = np.round(Z, 3)
    _, ui = np.unique(key, axis=0, return_index=True)
    Z = Z[np.sort(ui)]
    if Z.shape[0] > 1792:
        Z = Z[ctx.rng.choice(Z.shape[0], 1792, replace=False)]

    def pad(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0)
        return A

    def ev(z, fid):
        outf = []; outg = []
        for i in range(0, z.shape[0], 64 * 8):
            zz = z[i:i + 64 * 8]
            if fid >= 50:
                f, g = ctx.eval_z(zz)
            else:
                f, g = ctx.eval_z_lowfi(zz, fid)
            outf.append(np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3))
            outg.append(np.nan_to_num(np.asarray(g, float)))
        return np.concatenate(outf), np.concatenate(outg, 0)

    def race(z, steps, fid, lr, tscale, tstop):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            g = g.copy()
            if tscale == 0.0:
                g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if tscale != 0.0:
                step[:, tm] *= tscale
            z = np.clip(z - step, -14, 14)
            if ctx.elapsed() > tstop or ctx.remaining() < 2:
                break
        return z, best, bz

    FID = 10
    pool = pad(Z)
    if ctx.remaining() > 420:
        ev(pool[:64], FID)  # builds low-fi engine
        t_start = ctx.elapsed()
        t_switch = t_start + 0.5 * ctx.remaining()
        span_t = t_switch - t_start
        # rung 1: all rows
        z, best, bz = race(pool, 40, FID, 0.1, 0.0, t_start + 0.3 * span_t)
        o = np.argsort(best)[:max(256, pool.shape[0] // 3)]
        pool = z[o]; keep_bz = bz[o]
        # rung 2
        if ctx.elapsed() < t_switch:
            z, best, bz = race(pool, 50, FID, 0.08, 0.0, t_start + 0.65 * span_t)
            o = np.argsort(best)[:256]
            pool = z[o]; keep_bz = bz[o]
        # rung 3: refine 256 until switch, restart to best between blocks
        while ctx.elapsed() < t_switch - 10:
            z, best, bz = race(pool, 30, FID, 0.05, 0.0, t_switch)
            pool = bz
            keep_bz = bz
        cand = pad(keep_bz[:256])
    else:
        cand = pad(Z[:256])

    # full-fidelity rescoring of best low-fi iterates
    f, _ = ev(cand, 50)
    o = np.argsort(f)[:64]
    pool = cand[o]
    bestf = f[o].copy(); bestz = pool.copy()

    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0; blk = 0
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    while True:
        s += 1; blk += 1
        f, g = ev(pool, 50)
        imp = f < bestf
        bestf = np.where(imp, f, bestf)
        bestz[imp] = pool[imp]
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.10 * (1 - frac) + 0.012
        if blk >= 60:
            # return every row to its best point, fresh moments
            pool = bestz.copy()
            m = np.zeros_like(pool); v = np.zeros_like(pool)
            blk = 0; s = 0
            continue
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

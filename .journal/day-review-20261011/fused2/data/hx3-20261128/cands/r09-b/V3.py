import numpy as np

def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))
    B.race(pool, until=0.30)
    B.cut(pool, 64, by="low")
    zc = np.array(pool.z)[:64].copy()
    if zc.shape[0] < 64:
        zc = np.tile(zc, (64 // zc.shape[0] + 1, 1))[:64]
    rng = ctx.rng
    tun = np.where(np.asarray(ctx.tuning_mask).astype(bool))[0]
    lb = np.asarray(ctx.lb); ub = np.asarray(ctx.ub)
    f0, _ = ctx.eval_z_lowfi(zc, 10)
    fc = np.asarray(f0, dtype=float)
    steps = 14
    rnd = 0
    while ctx.elapsed() < 0.60 * ctx.budget:
        rnd += 1
        T = 0.03 * max(0.1, 1.0 - B.frac() / 0.6)
        # build proposals: discrete tuning flips + small noise
        xp = np.array(ctx.to_x(zc))
        n = xp.shape[0]
        if len(tun) > 0:
            for i in range(n):
                k = int(rng.integers(1, 5))
                idx = rng.choice(tun, size=min(k, len(tun)), replace=False)
                sh = rng.choice([-180.0, 180.0, -90.0, 90.0], size=len(idx))
                xp[i, idx] = np.clip(xp[i, idx] + sh, lb[idx], ub[idx])
        zp = np.array(ctx.to_z(xp)) + 0.05 * rng.standard_normal(xp.shape)
        z = np.vstack([zc, zp])
        m = np.zeros_like(z); v = np.zeros_like(z)
        bestf = np.full(z.shape[0], 1e18)
        bestz = z.copy()
        for t in range(1, steps + 1):
            f, g = ctx.eval_z_lowfi(z, 10)
            f = np.asarray(f, dtype=float)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestz[imp] = z[imp]
            m, v, d = ctx.adam(m, v, g, t)
            z = z - 0.06 * d
            if ctx.elapsed() > 0.62 * ctx.budget:
                break
        fcur, fprop = bestf[:n], bestf[n:]
        zcur, zpro = bestz[:n], bestz[n:]
        noise = -T * np.log(rng.random(n) + 1e-12)
        take = fprop < fcur + noise * 0.5
        zc = np.where(take[:, None], zpro, zcur)
        fc = np.where(take, fprop, fcur)
        ctx.log("round", rnd, "accepted", int(take.sum()), "best", float(fc.min()))
    pool2 = B.pool(ctx.to_x(zc))
    B.rerank_full(pool2, keep=64)
    B.refine(pool2, until=1.0)

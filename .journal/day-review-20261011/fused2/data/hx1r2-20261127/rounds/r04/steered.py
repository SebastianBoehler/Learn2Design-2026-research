import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, dtype=bool)
    free = ~tm
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)

    def ev(Z):
        n = Z.shape[0]
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, np.repeat(Z[-1:], pad, axis=0)], axis=0)
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z(Z[i:i + 64])
            fs.append(np.asarray(f)); gs.append(np.asarray(g))
        f = np.nan_to_num(np.concatenate(fs)[:n], nan=1e6, posinf=1e6)
        g = np.nan_to_num(np.concatenate(gs)[:n], nan=0.0, posinf=0.0, neginf=0.0)
        g[:, tm] = 0.0
        return f, g

    def to_z(X):
        return np.clip(np.asarray(ctx.to_z(X)), -30.0, 30.0)

    def descend(Z, steps, lr0, lr1):
        Z = Z.copy()
        m = np.zeros_like(Z); v = np.zeros_like(Z)
        bf = np.full(Z.shape[0], np.inf); bz = Z.copy()
        for s in range(1, steps + 1):
            f, g = ev(Z)
            imp = f < bf
            bf[imp] = f[imp]; bz[imp] = Z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            d = np.asarray(d); d[:, tm] = 0.0
            lr = lr0 + (lr1 - lr0) * (s - 1) / max(1, steps - 1)
            Z = Z - lr * d
        f, _ = ev(Z)
        imp = f < bf
        bf[imp] = f[imp]; bz[imp] = Z[imp]
        return bf, bz

    # stage 0: resonant transplants, rank
    X0 = np.asarray(ctx.resonate(ctx.transplant_all()))
    Z0 = to_z(X0)
    f0, _ = ev(Z0)
    order = np.argsort(f0)[:256]
    bf, bz = descend(Z0[order], 30, 0.15, 0.05)
    K = 128
    o = np.argsort(bf)[:K]
    cur_z = bz[o].copy(); cur_f = bf[o].copy()
    if cur_z.shape[0] < K:
        r = rng.integers(0, cur_z.shape[0], K - cur_z.shape[0])
        cur_z = np.concatenate([cur_z, cur_z[r]]); cur_f = np.concatenate([cur_f, cur_f[r]])
    K = cur_z.shape[0]

    res_vals = np.array([-360.0, -180.0, 0.0, 180.0, 360.0])
    tidx = np.where(tm)[0]
    H = 20
    hop = 0
    t0 = ctx.elapsed()
    total = max(1.0, ctx.budget - t0)
    while True:
        hop += 1
        prog = min(1.0, (ctx.elapsed() - t0) / total)
        T = 0.06 * (1 - prog) + 0.004 * prog
        Zk = cur_z.copy()
        for k in range(K):
            sig = np.exp(rng.uniform(np.log(0.2), np.log(1.5)))
            sub = (rng.random(dim) < rng.uniform(0.05, 0.4)) & free
            Zk[k, sub] += sig * rng.standard_normal(sub.sum())
            if len(tidx) and rng.random() < 0.35:
                nfl = rng.integers(1, 4)
                ch = rng.choice(tidx, size=min(nfl, len(tidx)), replace=False)
                for j in ch:
                    val = rng.choice(res_vals)
                    val = min(max(val, lb[j]), ub[j])
                    Xj = (val - lb[j]) / (ub[j] - lb[j])
                    Xj = min(max(Xj, 1e-12), 1 - 1e-12)
                    Zk[k, j] = np.clip(np.log(Xj / (1 - Xj)), -30, 30)
        nf, nz = descend(Zk, H, 0.08, 0.02)
        acc = (nf <= cur_f) | (rng.random(K) < np.exp(-np.clip(nf - cur_f, 0, 50) / T))
        acc &= (nf < 1000) | (cur_f >= 1000)
        cur_z[acc] = nz[acc]; cur_f[acc] = nf[acc]
        # perturb-and-restart: worst chains copy top chains
        if hop % 2 == 0:
            od = np.argsort(cur_f)
            nr = K // 10
            worst = od[-nr:]
            top = od[:max(1, K // 10)]
            src = rng.choice(top, size=nr)
            cur_z[worst] = cur_z[src]; cur_f[worst] = cur_f[src]
        if hop % 5 == 0:
            ctx.log("hop", hop, "best", float(cur_f.min()), "med", float(np.median(cur_f)))

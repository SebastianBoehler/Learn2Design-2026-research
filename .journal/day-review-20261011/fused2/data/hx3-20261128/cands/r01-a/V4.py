import numpy as np
import time

def search(ctx):
    rng = ctx.rng
    B = 64
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    eps = 1e-6
    tm = np.asarray(ctx.tuning_mask, bool)
    dim = ctx.dim

    def clipx(X):
        return np.clip(X, lb + eps * span, ub - eps * span)

    def clean(f, g):
        f = np.asarray(f, float).copy()
        g = np.asarray(g, float).copy()
        bad = ~np.isfinite(f)
        f[bad] = 1e9
        g[~np.isfinite(g)] = 0.0
        g[bad] = 0.0
        return f, g

    # ---- candidate pool: transplants and resonant twins
    try:
        T = np.asarray(ctx.transplant_all(), float)
    except Exception:
        T = np.zeros((0, dim))
    if T.ndim != 2 or T.shape[0] == 0:
        T = clipx(lb + span * rng.random((B, dim)))
    T = clipx(T)
    try:
        R = clipx(np.asarray(ctx.resonate(T), float))
        C = np.concatenate([T, R], 0)
    except Exception:
        C = T
    Cz = np.asarray(ctx.to_z(C), float)
    Cz = np.clip(Cz, -12, 12)

    # ---- screening (bounded to a fraction of the budget)
    n = Cz.shape[0]
    order = rng.permutation(n)
    Cz = Cz[order]
    scr = np.full(n, 1e9)
    i = 0
    t_limit = 0.15 * ctx.budget
    while i < n and (i == 0 or ctx.elapsed() < t_limit):
        blk = Cz[i:i + B]
        k = blk.shape[0]
        if k < B:
            blk = np.concatenate([blk, Cz[:B - k]], 0)
        f, _ = ctx.eval_z(blk)
        f, _ = clean(f, np.zeros((B, dim)))
        scr[i:i + k] = f[:k]
        i += B
    done = min(i, n)
    idx = np.argsort(scr[:done])
    top = idx[:40]
    rest = idx[40:]
    extra = rng.choice(rest, size=min(24, len(rest)), replace=False) if len(rest) else np.array([], int)
    sel = np.concatenate([top, extra]).astype(int)
    Z = Cz[sel]
    if Z.shape[0] < B:
        add = Cz[rng.integers(0, done, B - Z.shape[0])] + 0.3 * rng.standard_normal((B - Z.shape[0], dim))
        Z = np.concatenate([Z, add], 0)
    Z = Z[:B].copy()
    unused = [j for j in range(done) if j not in set(sel.tolist())]
    rng.shuffle(unused)

    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    st = np.zeros(B)
    bestf = np.full(B, 1e9)
    bestz = Z.copy()
    age = np.zeros(B)
    b1, b2, e = 0.9, 0.999, 1e-8

    it = 0
    stall = 0
    last_best = ctx.best()[0]
    round_len = 40
    hist = []
    while True:
        it += 1
        frac = min(1.0, ctx.elapsed() / ctx.budget)
        lr = 0.2 * (1 - frac) + 0.02 * frac
        f, g = ctx.eval_z(Z)
        f, g = clean(f, g)
        imp = f < bestf
        bestf[imp] = f[imp]
        bestz[imp] = Z[imp]
        st += 1
        age += 1
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g * g
        mh = m / (1 - b1 ** st)[:, None]
        vh = v / (1 - b2 ** st)[:, None]
        Z = Z - lr * mh / (np.sqrt(vh) + e)
        Z = np.clip(Z, -12, 12)

        if it % round_len == 0:
            cur = ctx.best()[0]
            hist.append(cur)
            if len(hist) >= 4 and hist[-4] - cur < 1e-3 * max(1.0, abs(cur)):
                stall = min(stall + 1, 5)
            else:
                stall = max(stall - 1, 0)
            rank = np.argsort(bestf)
            nrep = B // 4 + (B // 4) * (stall >= 2)
            elite = rank[:8]
            worst = rank[-nrep:]
            # rows infeasible for long are also replaced
            dead = np.where((bestf >= 1000) & (age > 3 * round_len))[0]
            worst = np.unique(np.concatenate([worst, dead]))
            sigma = 0.15 * (1 + stall)
            for w in worst:
                r = rng.random()
                if stall >= 2 and r < 0.4 and len(unused) > 0:
                    z0 = Cz[unused.pop()].copy()
                    z0 += 0.1 * rng.standard_normal(dim)
                elif stall >= 3 and r < 0.6:
                    # flip signs / re-draw some tunings of an elite
                    z0 = bestz[rng.choice(elite)].copy()
                    sel_t = tm & (rng.random(dim) < 0.2)
                    z0[sel_t] = -z0[sel_t] + 0.3 * rng.standard_normal(sel_t.sum())
                else:
                    z0 = bestz[rng.choice(elite)].copy()
                    mask = rng.random(dim) < 0.3
                    nz = rng.standard_normal(dim) * sigma
                    nz[tm] *= 2.0
                    z0 = z0 + mask * nz
                Z[w] = np.clip(z0, -12, 12)
                m[w] = 0
                v[w] = 0
                st[w] = 0
                age[w] = 0
                bestf[w] = 1e9
            ctx.log("it", it, "best", cur, "stall", stall, "t", round(ctx.elapsed(), 1))

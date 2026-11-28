import numpy as np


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

    b1, b2, e = 0.9, 0.999, 1e-8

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
    Cz = np.clip(np.asarray(ctx.to_z(C), float), -12, 12)

    # ---- screening
    n = Cz.shape[0]
    Cz = Cz[rng.permutation(n)]
    scr = np.full(n, 1e9)
    i = 0
    t_limit = 0.12 * ctx.budget
    t_first = None
    while i < n and (i == 0 or ctx.elapsed() < t_limit):
        blk = Cz[i:i + B]
        k = blk.shape[0]
        if k < B:
            blk = np.concatenate([blk, Cz[:B - k]], 0)
        f, _ = ctx.eval_z(blk)
        if t_first is None:
            t_first = ctx.elapsed()
        f, _ = clean(f, np.zeros((B, dim)))
        scr[i:i + k] = f[:k]
        i += B
    done = min(i, n)
    t_start = t_first if t_first is not None else ctx.elapsed()
    horizon = max(1.0, ctx.budget - t_start)

    def frac_now():
        return min(1.0, max(0.0, (ctx.elapsed() - t_start) / horizon))

    idx = np.argsort(scr[:done])
    top = idx[:192]
    rest = idx[192:]
    extra = rng.choice(rest, size=min(64, len(rest)), replace=False) if len(rest) else np.array([], int)
    pool = np.concatenate([top, extra]).astype(int)
    if len(pool) < B:
        pool = np.concatenate([pool, rng.integers(0, done, B - len(pool))])
    nblk = int(np.ceil(len(pool) / B))
    # pad pool to multiple of B
    if len(pool) % B:
        pool = np.concatenate([pool, rng.choice(pool, nblk * B - len(pool))])

    # ---- short Adam race over pool blocks
    race_steps = 25
    race_best_f = np.full(len(pool), 1e9)
    race_best_z = Cz[pool].copy()
    race_deadline = 0.30 * ctx.budget
    for b in range(nblk):
        if b > 0 and ctx.elapsed() > race_deadline:
            break
        sl = slice(b * B, (b + 1) * B)
        Zb = Cz[pool[sl]].copy()
        mb = np.zeros_like(Zb)
        vb = np.zeros_like(Zb)
        for s in range(1, race_steps + 1):
            f, g = ctx.eval_z(Zb)
            f, g = clean(f, g)
            imp = f < race_best_f[sl]
            race_best_f[sl][imp] = f[imp]
            tmp = race_best_z[sl]
            tmp[imp] = Zb[imp]
            race_best_z[sl] = tmp
            mb = b1 * mb + (1 - b1) * g
            vb = b2 * vb + (1 - b2) * g * g
            mh = mb / (1 - b1 ** s)
            vh = vb / (1 - b2 ** s)
            Zb = np.clip(Zb - 0.15 * mh / (np.sqrt(vh) + e), -12, 12)
        f, _ = ctx.eval_z(Zb)
        f, _ = clean(f, np.zeros((B, dim)))
        imp = f < race_best_f[sl]
        race_best_f[sl][imp] = f[imp]
        tmp = race_best_z[sl]
        tmp[imp] = Zb[imp]
        race_best_z[sl] = tmp

    order = np.argsort(race_best_f)
    # unique by pool index to avoid duplicate padding
    seen = set()
    sel_rows = []
    for j in order:
        key = int(pool[j])
        if key in seen:
            continue
        seen.add(key)
        sel_rows.append(j)
        if len(sel_rows) >= B:
            break
    Z = race_best_z[sel_rows].copy()
    if Z.shape[0] < B:
        add = Z[rng.integers(0, Z.shape[0], B - Z.shape[0])] + 0.2 * rng.standard_normal((B - Z.shape[0], dim))
        Z = np.concatenate([Z, add], 0)
    Z = np.clip(Z[:B], -12, 12)
    unused = [j for j in range(done) if j not in seen]
    rng.shuffle(unused)

    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    st = np.zeros(B)
    bestf = np.full(B, 1e9)
    bestz = Z.copy()
    age = np.zeros(B)

    it = 0
    stall = 0
    hist = []
    round_len = 40
    polished = False
    while True:
        it += 1
        fr = frac_now()
        lr = 0.2 * (1 - fr) + 0.02 * fr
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
        Z = np.clip(Z - lr * mh / (np.sqrt(vh) + e), -12, 12)

        # final polish: half the rows restart around the global best
        if (not polished) and fr > 0.92:
            polished = True
            try:
                bx = np.asarray(ctx.best()[1], float)
                bz = np.clip(np.asarray(ctx.to_z(clipx(bx[None, :])), float)[0], -12, 12)
                rank = np.argsort(bestf)
                for k, w in enumerate(rank[-(B // 2):]):
                    sc = 0.01 * (1 + 3 * (k / (B // 2)))
                    Z[w] = np.clip(bz + sc * rng.standard_normal(dim), -12, 12)
                    m[w] = 0
                    v[w] = 0
                    st[w] = 0
                    age[w] = 0
                    bestf[w] = 1e9
                bestz[rank[-1]] = bz
            except Exception:
                pass

        if it % round_len == 0 and not polished:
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
            dead = np.where((bestf >= 1000) & (age > 3 * round_len))[0]
            worst = np.unique(np.concatenate([worst, dead]))
            sigma = 0.15 * (1 + stall) * (1 - 0.5 * fr)
            for w in worst:
                r = rng.random()
                if stall >= 2 and r < 0.3 and len(unused) > 0:
                    z0 = Cz[unused.pop()].copy() + 0.1 * rng.standard_normal(dim)
                elif r < 0.5:
                    # uniform crossover of two elites plus light noise
                    a, b = rng.choice(elite, 2, replace=False)
                    cm = rng.random(dim) < 0.5
                    z0 = np.where(cm, bestz[a], bestz[b]) + 0.03 * rng.standard_normal(dim)
                elif stall >= 3 and r < 0.65:
                    z0 = bestz[rng.choice(elite)].copy()
                    sel_t = tm & (rng.random(dim) < 0.2)
                    z0[sel_t] = -z0[sel_t] + 0.3 * rng.standard_normal(int(sel_t.sum()))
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

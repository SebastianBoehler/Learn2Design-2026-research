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
    b1, b2, e = 0.9, 0.999, 1e-8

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

    # ---- candidates: transplants only
    try:
        T = np.asarray(ctx.transplant_all(), float)
    except Exception:
        T = np.zeros((0, dim))
    if T.ndim != 2 or T.shape[0] == 0:
        T = lb + span * rng.random((B, dim))
    C = clipx(T)
    Cz = np.clip(np.asarray(ctx.to_z(C), float), -12, 12)
    n = Cz.shape[0]
    Cz = Cz[rng.permutation(n)]

    # ---- screening
    scr = np.full(n, 1e9)
    i = 0
    t_first = None
    while i < n and (i == 0 or ctx.elapsed() < 0.12 * ctx.budget):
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
    if len(pool) % B:
        pool = np.concatenate([pool, rng.choice(pool, (-len(pool)) % B)])
    nblk = len(pool) // B

    # ---- short Adam race
    race_steps = 25
    rf = np.full(len(pool), 1e9)
    rz = Cz[pool].copy()
    for b in range(nblk):
        if b > 0 and ctx.elapsed() > 0.30 * ctx.budget:
            break
        lo, hi = b * B, (b + 1) * B
        Zb = Cz[pool[lo:hi]].copy()
        mb = np.zeros_like(Zb)
        vb = np.zeros_like(Zb)
        for s in range(1, race_steps + 2):
            f, g = ctx.eval_z(Zb)
            f, g = clean(f, g)
            imp = f < rf[lo:hi]
            if imp.any():
                rf[lo:hi][imp] = f[imp]
                rz[lo:hi][imp] = Zb[imp]
            if s > race_steps:
                break
            mb = b1 * mb + (1 - b1) * g
            vb = b2 * vb + (1 - b2) * g * g
            Zb = np.clip(Zb - 0.15 * (mb / (1 - b1 ** s)) / (np.sqrt(vb / (1 - b2 ** s)) + e), -12, 12)

    order = np.argsort(rf)
    seen = set()
    sel = []
    for j in order:
        key = int(pool[j])
        if key in seen:
            continue
        seen.add(key)
        sel.append(j)
        if len(sel) >= B:
            break
    Z = rz[sel].copy()
    if Z.shape[0] < B:
        add = Z[rng.integers(0, Z.shape[0], B - Z.shape[0])] + 0.1 * rng.standard_normal((B - Z.shape[0], dim))
        Z = np.concatenate([Z, add], 0)
    Z = np.clip(Z[:B], -12, 12)

    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    st = np.zeros(B)
    bestf = np.full(B, 1e9)
    bestz = Z.copy()
    age = np.zeros(B)
    lrm = np.ones(B)
    round_len = 50
    it = 0
    polished = False
    lr_hi, lr_lo = 0.2, 0.012

    while True:
        it += 1
        fr = frac_now()
        lr = lr_lo + (lr_hi - lr_lo) * (1 - fr) ** 1.5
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
        Z = np.clip(Z - (lr * lrm)[:, None] * mh / (np.sqrt(vh) + e), -12, 12)

        if (not polished) and fr > 0.85:
            polished = True
            try:
                rank = np.argsort(bestf)
                bx = np.asarray(ctx.best()[1], float)
                bz = np.clip(np.asarray(ctx.to_z(clipx(bx[None, :])), float)[0], -12, 12)
                elite = rank[:4]
                half = B // 2
                for k, w in enumerate(rank[-half:]):
                    sc = 0.005 * (1 + 3 * k / half)
                    base = bz if (k % 2 == 0) else bestz[elite[k % len(elite)]]
                    Z[w] = np.clip(base + sc * rng.standard_normal(dim), -12, 12)
                    m[w] = 0
                    v[w] = 0
                    st[w] = 0
                    age[w] = 0
                    bestf[w] = 1e9
                    lrm[w] = 0.5
            except Exception:
                pass

        if it % round_len == 0 and not polished and fr < 0.85:
            rank = np.argsort(bestf)
            elite = rank[:8]
            ncull = max(B // 8, int(round(B * (0.25 - 0.125 * fr))))
            worst = rank[-ncull:]
            dead = np.where((bestf >= 1000) & (age > 2 * round_len))[0]
            worst = np.unique(np.concatenate([worst, dead]))
            sigma = 0.15 * (1 - 0.5 * fr)
            for w in worst:
                r = rng.random()
                if r < 0.5:
                    a, b = rng.choice(elite, 2, replace=False)
                    cm = rng.random(dim) < 0.5
                    z0 = np.where(cm, bestz[a], bestz[b]) + 0.03 * rng.standard_normal(dim)
                elif r < 0.75:
                    z0 = bestz[rng.choice(elite)].copy()
                    mask = rng.random(dim) < 0.3
                    nz = rng.standard_normal(dim) * sigma
                    nz[tm] *= 2.0
                    z0 = z0 + mask * nz
                else:
                    z0 = bestz[rng.choice(elite[:4])] + 0.02 * rng.standard_normal(dim)
                Z[w] = np.clip(z0, -12, 12)
                m[w] = 0
                v[w] = 0
                st[w] = 0
                age[w] = 0
                bestf[w] = 1e9
            ctx.log("it", it, "best", ctx.best()[0], "t", round(ctx.elapsed(), 1))

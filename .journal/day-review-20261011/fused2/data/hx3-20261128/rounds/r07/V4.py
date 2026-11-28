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

    def tz(X):
        return np.clip(np.asarray(ctx.to_z(clipx(X)), float), -12, 12)

    # ---- candidate pool: transplants only
    try:
        T = np.asarray(ctx.transplant_all(), float)
    except Exception:
        T = np.zeros((0, dim))
    if T.ndim != 2 or T.shape[0] == 0:
        T = lb + span * rng.random((B, dim))
    T = clipx(T[rng.permutation(T.shape[0])])
    Cz = tz(T)
    n = Cz.shape[0]

    # ---- screening
    scr = np.full(n, 1e9)
    i = 0
    t_limit = 0.10 * ctx.budget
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
    nrand = min(32, len(rest))
    extra = rng.choice(rest, size=nrand, replace=False) if nrand else np.array([], int)
    P = [Cz[top], Cz[extra]]
    # resonant twins of the best screened transplants (small hedge)
    try:
        tw_src = T[idx[:32]]
        P.append(tz(np.asarray(ctx.resonate(tw_src), float)))
    except Exception:
        pass
    P = np.concatenate(P, 0)
    if P.shape[0] < B:
        P = np.concatenate([P, Cz[rng.integers(0, done, B - P.shape[0])]], 0)
    if P.shape[0] % B:
        need = B - P.shape[0] % B
        P = np.concatenate([P, P[rng.integers(0, P.shape[0], need)]], 0)
    npool = P.shape[0]
    nblk = npool // B

    # ---- short Adam race
    race_steps = 30
    rbf = np.full(npool, 1e9)
    rbz = P.copy()
    race_deadline = 0.28 * ctx.budget
    for b in range(nblk):
        if b > 0 and ctx.elapsed() > race_deadline:
            break
        lo, hi = b * B, (b + 1) * B
        Zb = P[lo:hi].copy()
        mb = np.zeros_like(Zb)
        vb = np.zeros_like(Zb)
        for s in range(1, race_steps + 2):
            f, g = ctx.eval_z(Zb)
            f, g = clean(f, g)
            cur_f = rbf[lo:hi]
            imp = f < cur_f
            cur_f[imp] = f[imp]
            rbf[lo:hi] = cur_f
            cz = rbz[lo:hi]
            cz[imp] = Zb[imp]
            rbz[lo:hi] = cz
            if s > race_steps:
                break
            mb = b1 * mb + (1 - b1) * g
            vb = b2 * vb + (1 - b2) * g * g
            mh = mb / (1 - b1 ** s)
            vh = vb / (1 - b2 ** s)
            Zb = np.clip(Zb - 0.15 * mh / (np.sqrt(vh) + e), -12, 12)

    order = np.argsort(rbf)[:B]
    Z = rbz[order].copy()
    unused = [j for j in idx[192:]]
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
    round_len = 50
    polished = False

    def reset(w, z0):
        Z[w] = np.clip(z0, -12, 12)
        m[w] = 0
        v[w] = 0
        st[w] = 0
        age[w] = 0
        bestf[w] = 1e9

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

        if (not polished) and fr > 0.92:
            polished = True
            try:
                bx = np.asarray(ctx.best()[1], float)
                bz = tz(bx[None, :])[0]
                rank = np.argsort(bestf)
                for k, w in enumerate(rank[-(B // 4):]):
                    sc = 0.01 * (1 + 3 * k / (B // 4))
                    reset(w, bz + sc * rng.standard_normal(dim))
                bestz[rank[-1]] = bz
            except Exception:
                pass

        if it % round_len == 0 and not polished and fr < 0.85:
            cur = ctx.best()[0]
            hist.append(cur)
            if len(hist) >= 4 and hist[-4] - cur < 1e-3 * max(1.0, abs(cur)):
                stall = min(stall + 1, 5)
            else:
                stall = max(stall - 1, 0)
            elite = np.argsort(bestf)[:8]
            score = np.where(age >= round_len, bestf, -1.0)
            nrep = B // 4 + (B // 4) * (stall >= 2)
            worst = [w for w in np.argsort(score)[-nrep:] if age[w] >= round_len]
            sigma = 0.12 * (1 + 0.5 * stall) * (1 - 0.5 * fr)
            for w in worst:
                r = rng.random()
                if stall >= 2 and r < 0.25 and len(unused) > 0:
                    z0 = Cz[unused.pop()] + 0.1 * rng.standard_normal(dim)
                elif r < 0.5:
                    a, c = rng.choice(elite, 2, replace=False)
                    cm = rng.random(dim) < 0.5
                    z0 = np.where(cm, bestz[a], bestz[c]) + 0.03 * rng.standard_normal(dim)
                else:
                    z0 = bestz[rng.choice(elite)].copy()
                    mask = rng.random(dim) < 0.3
                    nz = rng.standard_normal(dim) * sigma
                    nz[tm] *= 2.0
                    z0 = z0 + mask * nz
                reset(w, z0)
            ctx.log("it", it, "best", cur, "stall", stall, "t", round(ctx.elapsed(), 1))

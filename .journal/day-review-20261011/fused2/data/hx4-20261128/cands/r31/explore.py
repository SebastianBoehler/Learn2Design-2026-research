import numpy as np


def _pick(Z, key, k=64):
    n = Z.shape[0]
    key = np.where(np.isfinite(key), key, 1e9)
    order = np.argsort(key, kind="stable")
    diff = Z[:, None, :] - Z[None, :, :]
    D = np.sqrt((diff ** 2).sum(-1))
    iu = np.triu_indices(n, 1)
    thr = 0.1 * float(np.median(D[iu]))
    chosen, skipped = [], []
    for i in order:
        if len(chosen) >= k:
            break
        if chosen and D[i, chosen].min() < thr:
            skipped.append(i)
        else:
            chosen.append(i)
    for i in skipped:
        if len(chosen) >= k:
            break
        chosen.append(i)
    return np.array(chosen[:k])


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768

    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None
    full_ok = True
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        full_ok = False

    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    B.descend(pool, until=0.31, nfreq=nf)

    if nf is None or not full_ok:
        if pool.z.shape[0] > 64:
            B.cut(pool, 64)
        return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t,
                    bestlow=pool.low, use_low=nf is not None)

    rng = S.rng
    Zp = np.clip(np.asarray(pool.z, float), -14, 14)
    lowp = np.asarray(pool.low, float)
    n = Zp.shape[0]
    top = np.argsort(np.where(np.isfinite(lowp), lowp, 1e9))[:64]

    # differential-evolution children
    nc = 192
    Zc = np.empty((nc, Zp.shape[1]))
    for j in range(nc):
        a = Zp[top[rng.integers(len(top))]]
        b, c = rng.choice(n, 2, replace=False)
        F = rng.uniform(0.4, 0.9)
        mask = rng.random(Zp.shape[1]) < 0.7
        Zc[j] = a + F * mask * (Zp[b] - Zp[c])
    Zc = np.clip(Zc, -14, 14)

    Z = np.concatenate([Zp, Zc], 0)
    N = Z.shape[0]
    r = (-N) % 64
    if r:
        Z = np.concatenate([Z, Z[:r]], 0)
        N = Z.shape[0]
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    low = np.full(N, 1e9)
    s = 0

    t_end = S.T0 + 0.40 * S.total
    for _ in range(40):
        if ctx.elapsed() > t_end:
            break
        s += 1
        fs, gs = [], []
        for i in range(0, N, 64):
            f, g = ctx.eval_z_lowfi(Z[i:i + 64], 10)
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        low = np.minimum(low, f)
        m, v, dr = ctx.adam(m, v, g, s)
        Z = np.clip(Z - S.lr_now() * np.asarray(dr), -14, 14)

    # full-fidelity ranking of everything
    ff = []
    for i in range(0, N, 64):
        f, _ = ctx.eval_z(Z[i:i + 64])
        ff.append(np.asarray(f))
    full = np.concatenate(ff)
    try:
        idx = _pick(Z, full, 64)
    except Exception:
        idx = np.argsort(np.where(np.isfinite(full), full, 1e9))[:64]
    return dict(z=Z[idx], m=m[idx], v=v[idx], s=s,
                bestlow=np.minimum(low[idx], np.where(np.isfinite(full[idx]), full[idx], 1e9)),
                use_low=True)

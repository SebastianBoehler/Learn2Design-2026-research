import numpy as np


def _groups(labels):
    u = {}
    ids = np.zeros(len(labels), dtype=int)
    for i, l in enumerate(labels):
        ids[i] = u.setdefault(l, len(u))
    return ids, len(u)


def _recombine(Z, rng, n, ids, ng, sigma, tuning_mask):
    k = Z.shape[0]
    out = np.empty((n, Z.shape[1]))
    for c in range(n):
        a, b = rng.choice(k, size=2, replace=False)
        take_a = rng.random(ng) < 0.5
        mask = take_a[ids]
        child = np.where(mask, Z[a], Z[b])
        noise = rng.normal(0.0, sigma, size=child.shape)
        noise[tuning_mask] = 0.0
        out[c] = child + noise
    return out


def search(ctx):
    B = ctx.blocks
    rng = ctx.rng
    dim = ctx.dim

    kind_ids, n_kind = _groups([str(k) for k in ctx.kinds])
    comp_ids, n_comp = _groups([str(k).split("|")[0] for k in ctx.keys])
    tmask = np.asarray(ctx.tuning_mask).astype(bool)

    # 1. frozen-lock racing over library transplants and fresh resonant starts
    pool = B.pool(B.starts(n_fresh=192))
    B.race(pool, until=0.28)

    # 2. recombine the top survivors
    n = pool.n
    low = np.asarray(pool.low)[:n]
    order = np.argsort(low)
    top = np.asarray(pool.z)[order[:48]].copy()
    kids_k = _recombine(top, rng, 64, kind_ids, n_kind, 0.03, tmask)
    kids_c = _recombine(top, rng, 64, comp_ids, n_comp, 0.03, tmask)
    Zall = np.vstack([top, kids_k, kids_c])

    pool2 = B.pool(ctx.to_x(Zall))
    B.descend(pool2, until=0.40, max_steps=40, tuning_scale=0.0)
    B.cut(pool2, 64)

    # 3. commit: one full-fidelity evaluation, then low-fi descent with periodic full steps
    pool2.full[:] = 1e9
    B.step(pool2, nfreq=None)
    B.descend(pool2, until=1.0, full_every=24, refresh_s=100)

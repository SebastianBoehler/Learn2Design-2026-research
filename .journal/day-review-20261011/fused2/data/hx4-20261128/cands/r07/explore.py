import numpy as np


def _thin(pool, B, keep_min, tol):
    # drop rows that coincide with a better row (low-fi order) in the sigmoid chart
    z = pool.z
    n = z.shape[0]
    if n <= keep_min:
        return
    o = np.argsort(pool.low, kind="stable")
    sel = []
    for i in o:
        ok = True
        for j in sel:
            if np.max(np.abs(z[i] - z[j])) < tol:
                ok = False
                break
        if ok:
            sel.append(i)
    # never thin below keep_min: refill with best dropped rows
    if len(sel) < keep_min:
        rest = [i for i in o if i not in set(sel)]
        sel += rest[:keep_min - len(sel)]
    sel = np.array(sel[:max(keep_min, len(sel))])
    pool.z = z[sel]
    pool.m = pool.m[sel]
    pool.v = pool.v[sel]
    pool.low = pool.low[sel]
    try:
        pool.full = pool.full[sel]
    except Exception:
        pass


def explore(ctx, S):
    B = ctx.blocks
    long_run = ctx.budget > 900
    n_fresh = 512 if long_run else 384
    t_race = 0.38
    t_mid = 0.46 if long_run else 0.50
    t_end = 0.52 if long_run else 0.57

    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is not None:
        B.race(pool, until=t_race, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # unfreeze tunings, descend survivors
    B.descend(pool, until=t_mid, nfreq=nf)

    # thin near-duplicates, keep a 96-row pool for the final full-fidelity choice
    try:
        _thin(pool, B, 96, 0.05)
    except Exception:
        pass
    if pool.z.shape[0] > 96:
        B.cut(pool, 96)

    B.descend(pool, until=t_end, nfreq=nf)

    try:
        B.rerank_full(pool, keep=64)
    except Exception:
        B.cut(pool, 64)

    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

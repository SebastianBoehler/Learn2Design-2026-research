import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is not None:
        # phase 1: successive halving with tunings frozen
        B.race(pool, until=0.36, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend the 128 survivors
    B.descend(pool, until=0.47, nfreq=nf)

    # phase 3: choose the 64 by full-fidelity merit now, then give them more steps
    try:
        B.rerank_full(pool, keep=64)
    except Exception:
        B.cut(pool, 64)
    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    B.descend(pool, until=0.62, nfreq=nf)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

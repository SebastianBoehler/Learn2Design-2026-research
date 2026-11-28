import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))

    # compile probe for the low-fi grid; fall back to full-fidelity descent if unavailable
    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is not None:
        # phase 1: successive halving with tunings frozen
        B.race(pool, until=0.38, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # phase 2: staged unfreeze of tunings, descend survivors
    if B.frac() < 0.44:
        B.descend(pool, until=0.44, nfreq=nf, tuning_scale=0.3)
    if B.frac() < 0.50:
        B.descend(pool, until=0.50, nfreq=nf)

    # phase 3: a bit more descent, then pick the final 64 by full-fidelity merit
    if B.frac() < 0.57:
        B.descend(pool, until=0.57, nfreq=nf)

    if pool.z.shape[0] > 64:
        if B.frac() < 0.68:
            try:
                B.rerank_full(pool, keep=64)
            except Exception:
                B.cut(pool, 64)
        else:
            B.cut(pool, 64)

    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

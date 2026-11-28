import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))

    # compile probe for the low-fi grid; fall back to full fidelity descent if unavailable
    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is not None:
        # phase 1: successive halving with tunings frozen
        B.race(pool, until=0.45, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend the survivors
    B.descend(pool, until=0.58, nfreq=nf if nf is not None else None)
    B.cut(pool, 64)

    # phase 3: final descent on the 64 handed-over rows, commit at 70 %
    B.descend(pool, until=0.70, nfreq=nf if nf is not None else None)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

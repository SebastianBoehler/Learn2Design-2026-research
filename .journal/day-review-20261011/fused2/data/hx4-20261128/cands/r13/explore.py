import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768

    pool = B.pool(B.starts(n_fresh=n_fresh))

    # compile the 10-frequency engine and the full-fidelity engine up front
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

    # phase 1: 10-frequency successive halving, tunings frozen
    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=160, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    # phase 2a: unfreeze tunings on all survivors, then cut to 96
    B.descend(pool, until=0.33, nfreq=nf)
    if pool.z.shape[0] > 96:
        B.cut(pool, 96)

    # phase 2b: continue descent on the 96 until shortly before the commit
    B.descend(pool, until=0.365, nfreq=nf)

    # phase 3: one full-fidelity evaluation picks the final 64
    if full_ok and ctx.elapsed() < S.T0 + 0.72 * S.total:
        try:
            B.rerank_full(pool, keep=64)
        except Exception:
            B.cut(pool, 64)
    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

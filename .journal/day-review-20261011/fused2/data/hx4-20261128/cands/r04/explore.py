import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    n_fresh = 448 if ctx.budget <= 900 else 640
    pool = B.pool(B.starts(n_fresh=n_fresh))

    # pay the one-off compiles inside explore, early, so the stage fractions account for them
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
        # phase 1: successive halving, tunings frozen, wider survivor floor
        B.race(pool, until=0.36, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend all survivors, then thin to 128 by low-fi best
    B.descend(pool, until=0.45, nfreq=nf)
    if pool.z.shape[0] > 128:
        B.cut(pool, 128, by="low")

    # phase 3: descend the 128, then choose the final 64 by full-fidelity merit
    B.descend(pool, until=0.56, nfreq=nf)
    if full_ok:
        try:
            B.rerank_full(pool, keep=64)
        except Exception:
            B.cut(pool, 64)
    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

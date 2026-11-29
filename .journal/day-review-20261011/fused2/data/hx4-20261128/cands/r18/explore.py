import numpy as np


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
    # pay the full-fidelity compile up front
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        pass
    have25 = False
    if nf is not None:
        try:
            ctx.eval_z_lowfi(pool.z[:64], 25)
            have25 = True
        except Exception:
            have25 = False

    # phase 1: 10-frequency successive halving, tunings frozen
    if nf is not None:
        B.race(pool, until=0.24, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.24, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze, short 10-frequency descent
    if B.frac() < 0.30:
        B.descend(pool, until=0.29, nfreq=nf)

    # phase 3: 25-frequency descent of 80 survivors, only if time remains
    if have25 and B.frac() < 0.33:
        try:
            if pool.z.shape[0] > 80:
                B.cut(pool, 80)
            B.descend(pool, until=0.40, nfreq=25)
        except Exception:
            pass

    # phase 4: full-fidelity pick of 64
    try:
        B.rerank_full(pool, keep=64)
    except Exception:
        if pool.z.shape[0] > 64:
            B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

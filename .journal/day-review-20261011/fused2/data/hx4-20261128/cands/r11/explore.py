import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    use5 = short
    n_fresh = 3072 if short else 768

    pool = B.pool(B.starts(n_fresh=n_fresh))

    # 10-frequency engine probe (also compiles it)
    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    # phase 0: very wide 5-frequency pre-screen, tunings frozen
    if nf is not None and use5:
        try:
            ctx.eval_z_lowfi(pool.z[:64], 5)
        except Exception:
            use5 = False
        if use5:
            k = 0
            while k < 6 and B.frac() < 0.12:
                B.step(pool, nfreq=5, lr=0.1, tuning_scale=0.0)
                k += 1
            B.cut(pool, 512, by="low")
            # 5-grid scores are only a coarse filter; restart the running bests
            pool.low[:] = 1e9

    if nf is not None:
        # phase 1: 10-frequency successive halving, tunings frozen
        B.race(pool, until=0.36, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend survivors
    B.descend(pool, until=0.47, nfreq=nf)

    # phase 3: full-fidelity pick of the final 64, earlier than the r02 commit
    B.descend(pool, until=0.51, nfreq=nf)
    try:
        B.rerank_full(pool, keep=64)
    except Exception:
        B.cut(pool, 64)

    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

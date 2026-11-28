import numpy as np


def search(ctx):
    B = ctx.blocks
    # Coverage: all library transplants (snapped, deduplicated) + fresh resonant starts
    pool = B.pool(B.starts(n_fresh=192))

    # Phase 1: successive halving on the 10-freq grid, tunings frozen
    B.race(pool, until=0.22, rung_steps=30, keep=0.5, floor=192,
           lr=0.1, tuning_scale=0.0)
    B.cut(pool, 128)

    # Phase 2: low-fi descent with tunings free (locks get tuned)
    pool.reset_adam()
    B.descend(pool, until=0.40, nfreq=10, tuning_scale=1.0)
    B.cut(pool, 64)

    # Phase 3: first full-fidelity look, then low-fi descent with periodic full steps
    pool.full[:] = 1e9
    B.step(pool, nfreq=None)
    B.descend(pool, until=0.75, nfreq=10, full_every=24,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 4: commit the best rows and refine at full fidelity
    B.cut(pool, 32, by="full")
    B.refine(pool, until=1.0, lr0=0.08, lr1=0.01, tuning_scale=0.5)

    # Safety: if time remains (refine returned early), keep stepping at full fidelity
    while ctx.remaining() > 0:
        B.refine(pool, until=1.0, lr0=0.01, lr1=0.005, tuning_scale=0.5)

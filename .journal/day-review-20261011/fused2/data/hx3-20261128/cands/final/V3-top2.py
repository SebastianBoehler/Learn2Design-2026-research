import numpy as np


def _unused():
    pass


def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))

    # Phase 1: race on the 10-frequency grid, tunings frozen
    B.race(pool, until=0.18, rung_steps=25, keep=0.5, floor=128,
           lr=0.1, tuning_scale=0.0)
    B.cut(pool, 128)

    # Phase 1b: recombination of survivors, grouped by parameter kind
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = order[:32]
        kinds = np.array([str(k) for k in ctx.kinds])
        groups = [np.where(kinds == k)[0] for k in sorted(set(kinds))]
        rng = ctx.rng
        kids = []
        for _ in range(64):
            a, b = rng.choice(top, 2, replace=False)
            child = Z[a].copy()
            for gi in groups:
                if rng.random() < 0.5:
                    child[gi] = Z[b][gi]
            kids.append(child)
        Zall = np.vstack([Z[order[:128]], np.array(kids)])
        pool = B.pool(ctx.to_x(Zall))
        # short frozen-tuning race for the children together with parents
        B.descend(pool, until=0.24, nfreq=10, tuning_scale=0.0, lr=0.1)
        B.cut(pool, 128)
    except Exception:
        pass

    # Phase 2: tunings free so locks get tuned
    pool.reset_adam()
    B.descend(pool, until=0.36, nfreq=10, tuning_scale=1.0)
    B.cut(pool, 64)

    # Phase 3: first full look, descent with frequent full steps
    pool.full[:] = 1e9
    B.step(pool, nfreq=None)
    B.descend(pool, until=0.72, nfreq=10, full_every=16,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 4: commit and refine at full fidelity
    B.cut(pool, 32, by="full")
    B.refine(pool, until=1.0, lr0=0.08, lr1=0.01, tuning_scale=0.5)

    while ctx.remaining() > 0:
        B.refine(pool, until=1.0, lr0=0.01, lr1=0.005, tuning_scale=0.5)

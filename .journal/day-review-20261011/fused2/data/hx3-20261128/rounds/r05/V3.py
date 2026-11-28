import numpy as np


def search(ctx):
    B = ctx.blocks
    rng = ctx.rng
    kinds = np.array([str(k) for k in ctx.kinds])
    kind_groups = [np.where(kinds == k)[0] for k in sorted(set(kinds))]
    comps = np.array([str(k).split("|")[0] for k in ctx.keys])
    comp_groups = [np.where(comps == c)[0] for c in sorted(set(comps))]

    def make_kids(Z, top, n, noise=0.03, mode="mixed"):
        kids = []
        for i in range(n):
            a, b = rng.choice(top, 2, replace=False)
            child = Z[a].copy()
            if mode == "comp":
                groups = comp_groups
            elif mode == "kind":
                groups = kind_groups
            else:
                groups = kind_groups if (i % 2 == 0) else comp_groups
            for gi in groups:
                if rng.random() < 0.5:
                    child[gi] = Z[b][gi]
            if noise > 0:
                child = child + noise * rng.standard_normal(child.shape)
            kids.append(child)
        return np.array(kids)

    pool = B.pool(B.starts(n_fresh=256))

    # Phase 1: race on the 10-frequency grid, tunings frozen
    B.race(pool, until=0.16, rung_steps=25, keep=0.5, floor=128,
           lr=0.1, tuning_scale=0.0)
    B.cut(pool, 128)

    # Phase 1b: recombination (kind-wise and component-wise), frozen tunings
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = order[:32]
        kids = make_kids(Z, top, 96, noise=0.0, mode="mixed")
        Zall = np.vstack([Z[order[:128]], kids])
        pool = B.pool(ctx.to_x(Zall))
        B.descend(pool, until=0.22, nfreq=10, tuning_scale=0.0, lr=0.1)
        B.cut(pool, 128)
    except Exception:
        pass

    # Phase 2: tunings free so locks get tuned
    pool.reset_adam()
    B.descend(pool, until=0.27, nfreq=10, tuning_scale=1.0)

    # Phase 2b: component-wise recombination of tuned rows (locks stay with components)
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = order[:32]
        kids = make_kids(Z, top, 64, noise=0.01, mode="comp")
        Zall = np.vstack([Z[order[:128]], kids])
        pool = B.pool(ctx.to_x(Zall))
        pool.reset_adam()
    except Exception:
        pass
    B.descend(pool, until=0.33, nfreq=10, tuning_scale=1.0)
    B.cut(pool, 64)

    # Phase 3: first full look, descent with frequent full steps
    pool.full[:] = 1e9
    B.step(pool, nfreq=None)
    B.descend(pool, until=0.45, nfreq=10, full_every=12,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 3b: recombination of the full-fidelity elite
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        full = np.array(pool.full)[:n]
        order = np.argsort(full)
        elite = order[:16]
        kids = make_kids(Z, elite, 48, noise=0.02, mode="mixed")
        Zall = np.vstack([Z[elite], kids])
        pool = B.pool(ctx.to_x(Zall))
        pool.full[:] = 1e9
        B.step(pool, nfreq=None)
    except Exception:
        pass
    B.descend(pool, until=0.62, nfreq=10, full_every=12,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 4: commit and refine at full fidelity
    B.cut(pool, 32, by="full")
    B.refine(pool, until=1.0, lr0=0.08, lr1=0.01, tuning_scale=0.5)

    while ctx.remaining() > 0:
        B.refine(pool, until=1.0, lr0=0.01, lr1=0.005, tuning_scale=0.5)

import numpy as np


def search(ctx):
    B = ctx.blocks
    rng = ctx.rng
    kinds = np.array([str(k) for k in ctx.kinds])
    kind_groups = [np.where(kinds == k)[0] for k in sorted(set(kinds))]
    comps = np.array([str(k).split("|")[0] for k in ctx.keys])
    comp_groups = [np.where(comps == c)[0] for c in sorted(set(comps))]

    def make_kids(Z, top, n, groups_list, noise=0.0):
        kids = []
        for i in range(n):
            a, b = rng.choice(top, 2, replace=False)
            child = Z[a].copy()
            groups = groups_list[i % len(groups_list)]
            for gi in groups:
                if rng.random() < 0.5:
                    child[gi] = Z[b][gi]
            if noise > 0:
                child = child + noise * rng.standard_normal(child.shape)
            kids.append(child)
        return np.array(kids)

    pool = B.pool(B.starts(n_fresh=256))

    # Phase 1: race on the 10-frequency grid, tunings frozen
    B.race(pool, until=0.12, rung_steps=25, keep=0.5, floor=128,
           lr=0.1, tuning_scale=0.0)
    B.cut(pool, 128)

    # Phase 1b: kind-wise recombination, tunings still frozen
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = order[:32]
        kids = make_kids(Z, top, 96, [kind_groups])
        Zall = np.vstack([Z[order[:128]], kids])
        pool = B.pool(ctx.to_x(Zall))
        B.descend(pool, until=0.17, nfreq=10, tuning_scale=0.0, lr=0.1)
        B.cut(pool, 128)
    except Exception:
        pass

    # Phase 1c: component-wise recombination, tunings still frozen
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = order[:32]
        kids = make_kids(Z, top, 64, [comp_groups])
        Zall = np.vstack([Z[order[:128]], kids])
        pool = B.pool(ctx.to_x(Zall))
        B.descend(pool, until=0.23, nfreq=10, tuning_scale=0.0, lr=0.1)
        B.cut(pool, 64)
    except Exception:
        B.cut(pool, 64)

    # Phase 2: early first full look, partial tuning freedom
    pool.reset_adam()
    pool.full[:] = 1e9
    B.step(pool, nfreq=None, tuning_scale=0.5)
    B.descend(pool, until=0.45, nfreq=10, full_every=8, tuning_scale=0.5,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 3: full-fidelity recombination of the elite
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        full = np.array(pool.full)[:n]
        order = np.argsort(full)
        elite = order[:16]
        kids = make_kids(Z, elite, 48, [kind_groups, comp_groups], noise=0.02)
        Zall = np.vstack([Z[elite], kids])
        pool = B.pool(ctx.to_x(Zall))
        pool.full[:] = 1e9
        B.step(pool, nfreq=None, tuning_scale=0.5)
    except Exception:
        pass
    B.descend(pool, until=0.68, nfreq=10, full_every=8, tuning_scale=0.5,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 4: commit and refine at full fidelity
    B.cut(pool, 32, by="full")
    B.refine(pool, until=1.0, lr0=0.08, lr1=0.01, tuning_scale=0.5)

    while ctx.remaining() > 0:
        B.refine(pool, until=1.0, lr0=0.01, lr1=0.005, tuning_scale=0.5)

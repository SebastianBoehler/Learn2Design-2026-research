import numpy as np


def search(ctx):
    B = ctx.blocks
    rng = ctx.rng
    kinds = np.array([str(k) for k in ctx.kinds])
    kind_groups = [np.where(kinds == k)[0] for k in sorted(set(kinds))]
    comps = np.array([str(k).split("|")[0] for k in ctx.keys])
    comp_groups = [np.where(comps == c)[0] for c in sorted(set(comps))]
    nontune = np.where(~np.asarray(ctx.tuning_mask, dtype=bool))[0]
    if len(nontune) == 0:
        nontune = np.arange(ctx.dim)

    def diverse_top(Z, order, k, eps=0.05):
        chosen = []
        for i in order:
            if len(chosen) >= k:
                break
            ok = True
            for j in chosen:
                if np.mean(np.abs(Z[i][nontune] - Z[j][nontune])) < eps:
                    ok = False
                    break
            if ok:
                chosen.append(i)
        if len(chosen) < k:
            for i in order:
                if len(chosen) >= k:
                    break
                if i not in chosen:
                    chosen.append(i)
        return np.array(chosen)

    def make_kids(Z, top, n, noise=0.03):
        kids = []
        for i in range(n):
            a, b = rng.choice(top, 2, replace=False)
            child = Z[a].copy()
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

    # Phase 1b: recombination of diverse survivors
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        low = np.array(pool.low)[:n]
        order = np.argsort(low)
        top = diverse_top(Z, order, 48)
        kids = make_kids(Z, top, 128, noise=0.01)
        Zall = np.vstack([Z[order[:128]], kids])
        pool = B.pool(ctx.to_x(Zall))
        B.descend(pool, until=0.23, nfreq=10, tuning_scale=0.0, lr=0.1)
        B.cut(pool, 128)
    except Exception:
        pass

    # Phase 2: tunings free so locks get tuned
    pool.reset_adam()
    B.descend(pool, until=0.32, nfreq=10, tuning_scale=1.0)
    B.cut(pool, 64)

    # Phase 3: first full look, descent with frequent full steps
    pool.full[:] = 1e9
    B.step(pool, nfreq=None)
    B.descend(pool, until=0.50, nfreq=10, full_every=12,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 3b: second recombination round at full fidelity
    try:
        n = pool.n
        Z = np.array(pool.z)[:n]
        full = np.array(pool.full)[:n]
        order = np.argsort(full)
        elite = diverse_top(Z, order, 24, eps=0.03)
        kids = make_kids(Z, elite, 40, noise=0.02)
        Zall = np.vstack([Z[elite], kids])
        pool = B.pool(ctx.to_x(Zall))
        pool.full[:] = 1e9
        B.step(pool, nfreq=None)
    except Exception:
        pass
    B.descend(pool, until=0.72, nfreq=10, full_every=12,
              refresh_s=max(30.0, ctx.budget / 6.0), refresh_n=16, sigma=0.1)

    # Phase 4: commit and refine at full fidelity
    B.cut(pool, 32, by="full")
    B.refine(pool, until=1.0, lr0=0.08, lr1=0.01, tuning_scale=0.5)

    while ctx.remaining() > 0:
        B.refine(pool, until=1.0, lr0=0.01, lr1=0.005, tuning_scale=0.5)

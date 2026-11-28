import numpy as np


def _groups(ctx):
    kinds = {}
    comps = {}
    for i, k in enumerate(ctx.keys):
        kinds.setdefault(str(ctx.kinds[i]), []).append(i)
        comps.setdefault(k.split("|")[0], []).append(i)
    return [np.array(v) for v in kinds.values()], [np.array(v) for v in comps.values()]


def _children(ctx, Z, n, kind_groups, comp_groups, sigma=0.05):
    rng = ctx.rng
    P = Z.shape[0]
    w = 1.0 / (1.0 + np.arange(P))
    w = w / w.sum()
    out = np.empty((n, Z.shape[1]))
    for c in range(n):
        groups = kind_groups if c % 2 == 0 else comp_groups
        a, b = rng.choice(P, size=2, replace=False, p=w)
        row = Z[a].copy()
        for g in groups:
            if rng.random() < 0.5:
                row[g] = Z[b][g]
        row = row + sigma * rng.standard_normal(row.shape) * (rng.random(row.shape) < 0.1)
        out[c] = row
    return out


def _top(pool, k):
    n = pool.n
    low = np.asarray(pool.low)[:n]
    idx = np.argsort(low)[:k]
    return np.asarray(pool.z)[idx]


def _recombine(ctx, B, pool, n_parents, n_children, n_keep, kg, cg):
    parents = _top(pool, n_parents)
    kept = _top(pool, n_keep)
    kids = _children(ctx, parents, n_children, kg, cg)
    Z = np.vstack([kept, kids])
    return B.pool(ctx.to_x(Z))


def search(ctx):
    B = ctx.blocks
    kg, cg = _groups(ctx)

    pool = B.pool(B.starts(n_fresh=256))
    B.race(pool, until=0.20)

    # recombination round 1 (low-fi, tunings unfrozen)
    pool = _recombine(ctx, B, pool, 24, 128, 64, kg, cg)
    B.descend(pool, until=0.29, nfreq=10, max_steps=60, lr=0.1)

    # recombination round 2
    pool = _recombine(ctx, B, pool, 24, 128, 64, kg, cg)
    B.descend(pool, until=0.37, nfreq=10, max_steps=60, lr=0.08)

    # commit to full fidelity
    B.cut(pool, 128)
    B.rerank_full(pool, keep=64)
    B.refine(pool, until=0.75, lr0=0.12, lr1=0.03, tuning_scale=0.5)

    # late refresh: worst rows restart from the best, then finish
    B.refresh(pool, 16, 0.05)
    B.refine(pool, until=1.0, lr0=0.04, lr1=0.01, tuning_scale=0.3)

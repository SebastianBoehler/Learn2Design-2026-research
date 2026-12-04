"""R1 qdrace: global40 racing with MAP-Elites-style niche survival by the donor's power-route family.

ST1: our endpoints sit at the floor of their design family at 3.5 MW, and the leaders reach -0.92 in a more
power-efficient family at the same power; GS1/HX: halving by loss alone concentrates the race on the family whose
transplants descend fastest in the first 50 steps. Here every start carries its donor's coarse power family on its
own topology (ST1 diagnostics: components at the hard limit, legs > 3 MW, series pairs; fresh starts form one
niche). Each rung and the full-fidelity cut first keep the best row of every niche (up to a quarter of the slots,
best niches first), then fill by loss. Everything else is BASE (steered-r14).
"""
import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    nlib = len(ctx.library)
    diag = list(ctx.donor_diag) if ctx.donor_diag is not None else [None] * nlib
    cols = list(ctx.diag_cols) if ctx.diag_cols else []
    want = [cols.index(c) for c in ("n_hard_at_limit", "legs_gt3MW", "series3") if c in cols]
    names = {}
    niche = np.zeros(Z.shape[0], int)
    for i in range(Z.shape[0]):
        if i >= nlib:
            key = "fresh"
        elif diag[i] is None or len(want) < 3:
            key = "unknown"
        else:
            key = tuple(int(round(float(diag[i][j]))) for j in want)
        niche[i] = names.setdefault(key, len(names))
    n = Z.shape[0]
    if n > 1024:
        idx = ctx.rng.choice(n, 1024, replace=False)
        Z, niche = Z[idx], niche[idx]
    def pad(A, nn):
        r = (-A.shape[0]) % 64
        if r:
            j = ctx.rng.integers(0, A.shape[0], r)
            A, nn = np.concatenate([A, A[j]], 0), np.concatenate([nn, nn[j]])
        return A, nn
    Z, niche = pad(Z, niche)
    ctx.log("niches", len(set(niche.tolist())), "of", len(names))

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr, m=None, v=None):
        if m is None:
            m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best, bz, m, v

    def top(z, score, k, nn):
        order = np.argsort(score)
        seen, elite = set(), []
        for i in order:
            if nn[i] not in seen:
                seen.add(nn[i]); elite.append(int(i))
        elite = elite[:max(1, k // 4)]
        rest = [int(i) for i in order if int(i) not in set(elite)]
        return np.array(elite + rest[:k - len(elite)])

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        t0 = ctx.elapsed()
        # first call builds the low-fidelity engine
        ev(Z[:64], FID)
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool, pn = Z, niche
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)
            k = max(128, pool.shape[0] // 2)
            o = top(z, best, k, pn)
            pool, pn = z[o], pn[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)), "niches", len(set(pn.tolist())))
        # extra low-fi steps on the 128 survivors until switch time
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
        pool, pn = pad(pool, pn)
    else:
        pool, pn = pad(Z[:256], niche[:256])

    # full fidelity: re-rank, then 64 survivors
    f, _ = ev(pool, 50)
    o = top(pool, f, 64, pn)
    pool = pool[o]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

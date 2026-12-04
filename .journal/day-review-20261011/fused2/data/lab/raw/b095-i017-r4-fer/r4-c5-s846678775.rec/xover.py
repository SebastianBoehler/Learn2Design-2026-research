"""R1 xover: global40 racing whose low-fidelity survivor phase recombines survivors by whole components.

KL1 found about a quarter of the library's advantage is joint (whole-design) structure that per-coordinate tables miss;
the race's survivors are all solved on this target, so their keys align exactly. Each child takes every component
(mirror with its tuning, suspension mass and its spaces; laser; squeezer) from one of two tournament-chosen parents
(uniform block crossover, a genetic algorithm with an Adam inner loop). Parents and children descend 30 low-fidelity
steps together and the best half survives. Everything else is BASE (steered-r14).
"""
import numpy as np

HOP_FROM = 256   # start hopping once the race is down to this many rows
HOP_STEPS = 30


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    kinds = list(ctx.kinds)
    comp = []
    for key in ctx.keys:
        c = str(key).split("|")[0].strip("'\" ")
        comp.append(c[:-3] if c.endswith("sus") else c)
    blocks = {}
    for j, c in enumerate(comp):
        blocks.setdefault(c, []).append(j)
    blocks = [np.array(b) for b in blocks.values()]
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    n = Z.shape[0]
    if n > 1024:
        idx = ctx.rng.choice(n, 1024, replace=False)
        Z = Z[idx]

    def pad(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0)
        return A
    Z = pad(Z)

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    def mutate(P, fit=None):
        n = P.shape[0]
        C = P.copy()
        for i in range(n):
            a, b = ctx.rng.integers(0, n, 2), ctx.rng.integers(0, n, 2)
            pa, pb = min(a), min(b)  # rows are in survival order: lower index = fitter (tournament of 2)
            if pa == pb:
                pb = (pb + 1) % n
            C[i] = P[pa]
            for blk in blocks:
                if ctx.rng.random() < 0.5:
                    C[i, blk] = P[pb, blk]
        return C

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > HOP_FROM and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, True, 0.1)
            o = np.argsort(best)[:max(HOP_FROM, pool.shape[0] // 2)]
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        npar = pool.shape[0] // 2
        rounds = 0
        while ctx.elapsed() < t_switch - 15:
            A = np.concatenate([pool, mutate(pool)], 0)
            z, best = race(A, HOP_STEPS, FID, True, 0.08)
            o = np.argsort(best)[:max(128, npar if rounds == 0 else pool.shape[0])]
            kids = int(np.sum(o >= pool.shape[0]))
            pool = z[o]
            rounds += 1
            ctx.log("hop", rounds, pool.shape[0], "children kept", kids, float(np.min(best)))
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]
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

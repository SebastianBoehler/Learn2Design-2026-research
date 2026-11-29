"""R1 ffknn: ffrace whose 1024-start cap keeps the donors whose topology agrees most with the target.

Memory-of-motion warm starting (Lembono et al. 2020): query a library of solved problems by a problem encoding.
A positional transplant copies values key by key, so a donor whose 3x3 cell and port types agree with the target at
more positions hands over values that mean the same component. The encoding is the public topology string (cell and
port letters); similarity = number of agreeing positions. The cap keeps 896 most similar donors (ties random) + 128
fresh resonant starts, instead of a random 1024. Otherwise identical to ffrace:

BASE compiles a 10-frequency engine on the clock (~100 s) and logs its first full-fidelity value only at ~290-305 s
of a 1200 s run (none at all before ~0.2 of any budget), so it has nothing to show at 5 minutes. The leaders are at
-0.87 by their first checkpoint: their edge is the start, not the loop (owner steer, Nov 29). Here every start
(lib-v5 transplants + fresh resonant, BASE's random 1024 cap) gets a short full-fidelity audition (INIT1: a short
audition, not priors, predicts donor fit), then halving 1024 -> 256 -> 64 with tunings frozen as in BASE's race, then
BASE's full-fidelity descent on 64 rows until the hand-over. Every row is scored, so depth shows from the first
minute. The S2fTX tail is unchanged.
"""
import numpy as np

RUNGS = ((6, 256), (20, 64))  # (full-fidelity Adam steps, survivors)


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    nlib = len(ctx.library)
    tgt = str(ctx.topology)
    sim = np.array([sum(1 for a, b in zip(str(e["topology"]), tgt) if a == b and a != "-") for e in ctx.library],
                   float)
    sim = sim + 0.01 * ctx.rng.random(nlib)
    keep_lib = np.argsort(-sim)[:896]
    fresh = np.arange(nlib, Z.shape[0])
    if len(fresh) > 128:
        fresh = ctx.rng.choice(fresh, 128, replace=False)
    ctx.log("knn cap: similarity kept", float(sim[keep_lib].min()), "to", float(sim[keep_lib].max()),
            "of", float(sim.min()), "to", float(sim.max()))
    Z = Z[np.concatenate([keep_lib, fresh]).astype(int)]
    r = (-Z.shape[0]) % 64
    if r:
        Z = np.concatenate([Z, Z[ctx.rng.integers(0, Z.shape[0], r)]], 0)

    def ev(z):
        f, g = ctx.eval_z(z)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def race(z, steps, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
        return z, best

    pool = Z
    for steps, keep in RUNGS:
        z, best = race(pool, steps, 0.1)
        pool = z[np.argsort(best)[:keep]]
        ctx.log("ff rung", pool.shape[0], float(np.min(best)))

    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

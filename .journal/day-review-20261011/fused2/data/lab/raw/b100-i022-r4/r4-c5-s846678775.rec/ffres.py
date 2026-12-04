"""R1 ffres: ffrace plus a fully locked sibling of every start (every tuning written to resonance at the bound).

PF0/PZ1/PF1: locks must be written at the bound and carry most of a transplant's value; lib-v5 transplants have 0.71
of their tunings locked (GM1 census) because a positional transplant puts a donor's lock on a key that may belong to a
different component. Resonance stage 0: the unlocked rest includes real routing phases, so locking everything can
also destroy value. Both versions enter the full-fidelity audition (1024 random starts + their 1024 locked siblings,
4 steps each) and the audition decides. Otherwise identical to ffrace:

BASE compiles a 10-frequency engine on the clock (~100 s) and logs its first full-fidelity value only at ~290-305 s
of a 1200 s run (none at all before ~0.2 of any budget), so it has nothing to show at 5 minutes. The leaders are at
-0.87 by their first checkpoint: their edge is the start, not the loop (owner steer, Nov 29). Here every start
(lib-v5 transplants + fresh resonant, BASE's random 1024 cap) gets a short full-fidelity audition (INIT1: a short
audition, not priors, predicts donor fit), then halving 1024 -> 256 -> 64 with tunings frozen as in BASE's race, then
BASE's full-fidelity descent on 64 rows until the hand-over. Every row is scored, so depth shows from the first
minute. The S2fTX tail is unchanged.
"""
import numpy as np

RUNGS = ((4, 256), (20, 64))  # (full-fidelity Adam steps, survivors)


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    n = Z.shape[0]
    if n > 1024:
        Z = Z[ctx.rng.choice(n, 1024, replace=False)]
    Z = np.concatenate([Z, np.clip(np.asarray(ctx.to_z(ctx.resonate(ctx.to_x(Z))), float), -14, 14)], 0)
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

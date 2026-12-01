"""C1 R10 fffloor: ffanneal with the descent's lr floor at 0.005 instead of 0.015 (start unchanged at 0.135), so
the rows read at 300 s are annealed further. Nothing else differs.

Parent: C1 R7 ffanneal (run by c1_ffanneal_runner.py, global-frac 0.25: the phase ends at 300 s of 1,200): ffrace's
full-fidelity frame (no low-fi engine: 1024 starts x 6 frozen steps -> 256 x 20 -> 64), then BASE's 64-row descent
with its lr annealed from 0.12 to 0.015 by the end of the phase, so the 300-s read-out sees fully annealed rows;
then i006's 8-lineage S2fTX tail for 900 s.

Evidence: main-lab ffrace (i021) was ~0.135 deeper than BASE at 300 s and ~0.05 shallower at 1,200 s with BASE's
4-row tail; C1 i006 showed annealing to the read-out adds ~0.05 at 300 s and a wider tail is level-to-better late.
"""
import numpy as np

RUNGS = ((6, 256), (20, 64))
LR_FLOOR = 0.005  # ffanneal: 0.015 (start 0.135 in both)  # (full-fidelity Adam steps with tunings frozen, survivors)


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > 1024:
        Z = Z[ctx.rng.choice(Z.shape[0], 1024, replace=False)]
    r = (-Z.shape[0]) % 64
    if r:
        Z = np.concatenate([Z, Z[ctx.rng.integers(0, Z.shape[0], r)]], 0)

    def ev(z):
        f, g = ctx.eval_z(z)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    pool = Z
    for steps, keep in RUNGS:
        m = np.zeros_like(pool); v = np.zeros_like(pool)
        best = np.full(pool.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(pool)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            pool = np.clip(pool - 0.1 * d, -14, 14)
        pool = pool[np.argsort(best)[:keep]]
        ctx.log("ffanneal rung", pool.shape[0], float(np.min(best)))

    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining() - 2.0, 1.0)  # lr reaches its floor just before the phase end
    s = 0
    while True:
        s += 1
        f, g = ev(pool)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.13 * (1 - frac) + LR_FLOOR
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

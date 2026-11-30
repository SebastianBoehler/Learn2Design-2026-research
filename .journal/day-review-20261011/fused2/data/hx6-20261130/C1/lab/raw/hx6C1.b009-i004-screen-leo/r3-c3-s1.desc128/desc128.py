"""C1 R4 desc128 (run by c1_desc128_runner.py with --global-frac 0.55, so the phase ends at 660 s of 1,200): i002's
race and switch at 128, but all 128 survivors descend at full fidelity until T_CUT of the phase (480 s), then the 64
best by full-fi value so far continue to the hand-over at 660 s. The hand-over/commit basin is chosen after ~270 s of
full-fi descent instead of ~65 s.

Parent i002 (sw128): BASE's race switching to full fidelity at 128 (i001's lever, without its head), then a full-fidelity
selection rung: all 128 race survivors descend at full fidelity (tunings free, BASE's descent) for a quarter of the
remaining phase, and the 64 with the best full-fidelity value so far continue to the hand-over.

i001 (b006): the 300-s gain came from the earlier switch; its full-fi head never beat the race survivors and delayed
the race ~20 s. BASE picks its final 64 from one full-fi evaluation of 128 rows whose tunings were frozen during the
low-fi race, so the hand-over basin is decided before any full-fi descent. Racing 128 at full fidelity first lets
the cut see which basins descend, not where they start.
"""
import numpy as np

FID = 10
T_CUT = 480.0 / 660.0  # of the phase: end of the 128-row full-fi descent


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > 1024:
        Z = Z[ctx.rng.choice(Z.shape[0], 1024, replace=False)]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0) if r else A
    Z = pad(Z)

    def ev(z, fid):
        f, g = ctx.eval_z(z) if fid >= 50 else ctx.eval_z_lowfi(z, fid)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def frozen_race(z, steps, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, FID)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    phase_end = ctx.elapsed() + ctx.remaining()
    pool = Z
    if ctx.remaining() > 330:
        ev(Z[:64], FID)  # builds the low-fi engine (as BASE)
        t_latest = 0.62 * phase_end
        while pool.shape[0] > 128 and ctx.elapsed() < t_latest:
            z, best = frozen_race(pool, 50, 0.1)
            pool = z[np.argsort(best)[:max(128, pool.shape[0] // 2)]]
            ctx.log("sw128 rung", pool.shape[0], float(np.min(best)))
        pool = pad(pool)
    else:
        pool = Z[:128]

    # full fidelity: BASE's descent schedule over the whole remaining phase; selection rung on 128 first
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    t_cut = T_CUT * phase_end
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    best = np.full(pool.shape[0], np.inf)
    s = 0
    cut = pool.shape[0] <= 64
    while True:
        s += 1
        f, g = ev(pool, 50)
        best = np.minimum(best, f)
        if not cut and ctx.elapsed() >= t_cut:
            o = np.argsort(best)[:64]
            pool, m, v, best, f, g = pool[o], m[o], v[o], best[o], f[o], g[o]
            cut = True
            ctx.log("sw128 cut", s, float(best[0]), float(best[-1]))
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

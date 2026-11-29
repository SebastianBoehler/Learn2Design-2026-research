"""R2 wide: ffhand with global40-style breadth before commit: every start is auditioned (no random 1024 cap) and
512 survivors enter BASE's low-fidelity race.

R1 nocap (BASE frame, low-fi audition of every start) was within noise, but there the audition was a 25-step low-fi
rung; here the first cut is a short full-fidelity audition (AUD_STEPS) of all lib-v5 transplants + fresh resonant
starts (~2,100 rows), so the price of breadth is ~2x the audition evaluations, and the race starts from 512 rather
than 256 (one more halving rung, as in BASE's 1024 -> 128 race).
Basin-selection mechanism tested: whether the deepest basins (reached by ~16 % of runs, atlas Nov 29) are missed
because the random cap drops their donors, i.e. whether more breadth before commit changes the hand-over valley.
"""
import numpy as np

AUD_STEPS, KEEP, CAP, FID = 4, 512, 100000, 10


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.clip(np.asarray(ctx.transplant_all(), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > CAP:
        Z = Z[ctx.rng.choice(Z.shape[0], CAP, replace=False)]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0) if r else A

    def ev(z, fid):
        f, g = ctx.eval_z(z) if fid >= 50 else ctx.eval_z_lowfi(z, fid)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def race(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    Z = pad(Z)
    z, best = race(Z, AUD_STEPS, 50, 0.1)
    pool = z[np.argsort(best)[:KEEP]]
    ctx.log("ff audition", Z.shape[0], "->", pool.shape[0], float(np.min(best)))

    if ctx.remaining() > 330:
        ev(pool[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, 0.1)
            pool = z[np.argsort(best)[:max(128, pool.shape[0] // 2)]]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _ = race(pool, 40, FID, 0.06)
        pool = pad(pool)

    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart, dur, s = ctx.elapsed(), max(ctx.remaining(), 1.0), 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        lr = 0.12 * (1 - min((ctx.elapsed() - tstart) / dur, 1.0)) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

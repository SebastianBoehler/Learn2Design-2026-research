"""C1 R3 late2: i002 (sw128) unchanged up to 0.625 of the phase (300 s of a 1,200-s run), except that the 128-row
full-fidelity selection rung lasts until then; then a second low-fi race over the starts BASE's random 1024 cap left
out (~800: library + fresh), 30-step rungs to 128, full-fi re-rank, and the 16 best new rows join the 48 best old rows
for the final 64-row descent (the hand-over tracker indexes 64-row calls, which start only here).
Rationale: after 300 s the early read-out is fixed and the S2fTX tail polishes the hand-over for 720 s, so the
300-480 s window is cheap room for coverage of unseen starts.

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
T_LATE = 0.625  # of the phase: end of the 128-row rung and start of the second race
N_OLD, N_NEW = 48, 16


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    rest = Z[:0]
    if Z.shape[0] > 1024:
        idx = ctx.rng.choice(Z.shape[0], 1024, replace=False)
        keep = np.zeros(Z.shape[0], bool); keep[idx] = True
        Z, rest = Z[idx], Z[~keep]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0) if r else A
    Z = pad(Z)

    def ev(z, fid):
        f, g = ctx.eval_z(z) if fid >= 50 else ctx.eval_z_lowfi(z, fid)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def frozen_race(z, steps, lr, fid=FID):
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

    # full fidelity: 128-row descent (BASE's schedule) until T_LATE; untracked (128-row calls)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    t_late = T_LATE * phase_end

    def descend(pool, m, v, best, s, until):
        while ctx.elapsed() < until:
            s += 1
            f, g = ev(pool, 50)
            best = np.minimum(best, f)
            frac = min((ctx.elapsed() - tstart) / dur, 1.0)
            lr = 0.12 * (1 - frac) + 0.015
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            step[:, tm] *= 0.3
            pool = np.clip(pool - step, -14, 14)
        return pool, m, v, best, s

    m = np.zeros_like(pool); v = np.zeros_like(pool)
    best = np.full(pool.shape[0], np.inf)
    pool, m, v, best, s = descend(pool, m, v, best, 0, t_late)
    o = np.argsort(best)[:N_OLD]
    pool, m, v, best = pool[o], m[o], v[o], best[o]
    ctx.log("late2 old cut", s, float(best[0]), float(best[-1]))

    # second low-fi race over the starts the cap left out
    new = rest
    if new.shape[0] >= 64 and ctx.remaining() > 60:
        new = pad(new)
        while new.shape[0] > 128:
            z, nb = frozen_race(new, 30, 0.1)
            new = z[np.argsort(nb)[:max(128, new.shape[0] // 2)]]
            ctx.log("late2 rung", new.shape[0], float(np.min(nb)))
        new = pad(new)
        f, _ = ev(new, 50)
        o = np.argsort(f)[:N_NEW]
        new, nf = new[o], f[o]
        ctx.log("late2 new", float(nf[0]), "old best", float(best[0]))
    else:
        new = Z[:0]  # nothing left out: pad the old rows to 64
    pool = pad(np.concatenate([pool, new], 0))
    # fresh Adam state for all 64 (as BASE at its switch); the lr keeps following the phase clock
    descend(pool, np.zeros_like(pool), np.zeros_like(pool), np.full(pool.shape[0], np.inf), 0, np.inf)

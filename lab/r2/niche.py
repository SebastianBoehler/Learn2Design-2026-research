"""R2 niche: ffhand whose survivor cuts keep distinct routing patterns (clearing) instead of the top-k by loss.

Atlas (Nov 29): ~9 power-route basins per topology, the deepest reached by ~16 % of runs, 70 % of basins visited once,
and at run end the rows mostly do not share the winning basin. R1 qdrace niched by the DONOR's power family (ST1 on
the donor topology) and was level; a positional transplant does not keep the donor's routing. Here the niche key is
the start's own lock pattern on this target: each tuning is +1/-1 when written at the bound (|u - 1/2| > LOCK_U) and
0 otherwise; tunings are frozen through the race, so the pattern is the row's routing choice (which cavities sit on or
off resonance). Clearing (Petrowski 1996): in loss order, a row is kept only if fewer than KAPPA kept rows lie within
Hamming radius R (fraction of tunings that differ) of it; the cut is filled by loss afterwards. R is the RADIUS_Q
quantile of pairwise distances among the candidates (adaptive per topology). Applied at the audition cut, every
low-fi halving and the full-fidelity re-rank to 64 (the hand-over's 16 chains are then picked from those 64).
Basin-selection mechanism tested: survivor diversity across routing basins until full fidelity can tell them apart.
"""
import numpy as np

AUD_STEPS, KEEP, CAP, FID = 6, 256, 1024, 10
LOCK_U, KAPPA, RADIUS_Q = 0.45, 2, 0.1


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * np.asarray(z, float)))


def clear(z, score, k, tm):
    """Indices of k rows: clearing by lock-pattern Hamming distance in score order, then the next best by score."""
    u = sigmoid(z[:, tm])
    sig = np.where(u > 0.5 + LOCK_U, 1, np.where(u < 0.5 - LOCK_U, -1, 0)).astype(np.int8)
    order = np.argsort(score)
    if sig.shape[1] == 0 or k >= len(order):
        return order[:k]
    sub = sig[order[:min(len(order), 4 * k)]]
    dmat = (sub[:, None, :] != sub[None, :, :]).mean(-1)
    iu = np.triu_indices(len(sub), 1)
    r = float(np.quantile(dmat[iu], RADIUS_Q)) if len(iu[0]) else 0.0
    keep = []
    for a in range(len(sub)):
        if len(keep) == k:
            break
        if np.sum(dmat[a, keep] <= r) < KAPPA:
            keep.append(a)
    keep = [int(order[a]) for a in keep]
    rest = [int(i) for i in order if int(i) not in set(keep)]
    return np.array(keep + rest[:k - len(keep)], int)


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
    pool = z[clear(z, best, KEEP, tm)]
    ctx.log("ff audition", Z.shape[0], "->", pool.shape[0], float(np.min(best)))

    if ctx.remaining() > 330:
        ev(pool[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, 0.1)
            pool = z[clear(z, best, max(128, pool.shape[0] // 2), tm)]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _ = race(pool, 40, FID, 0.06)
        pool = pad(pool)

    f, _ = ev(pool, 50)
    pool = pool[clear(pool, f, 64, tm)]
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

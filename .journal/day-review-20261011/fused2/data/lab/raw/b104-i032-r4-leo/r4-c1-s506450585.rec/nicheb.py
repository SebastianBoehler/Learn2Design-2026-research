"""R3 nicheb: BASE (steered-r14) whose survivor cuts use lock-pattern clearing instead of the top-k by loss.

lab/r2/niche.py puts the clearing in the ffhand frame; R2 ffhand (b020) showed that frame's first cut selects shallower
basins, so this variant keeps BASE call for call and changes only `top()`: every low-fi halving (1024 -> 512 -> 256
-> 128) and the full-fidelity re-rank to 64 keep at most KAPPA rows per lock-pattern niche (tunings at the bound,
+1/-1/0; Hamming radius = RADIUS_Q quantile of pairwise distances among the 4k best), then fill by loss (Petrowski 1996).
R1 qdrace niched by the donor's power family and was level; here the niche is the row's own routing choice on the
target, which the frozen-tuning race keeps fixed.
Basin-selection mechanism tested: survivor diversity across routing basins until full fidelity can tell them apart.
"""
import numpy as np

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
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    # order by donor loss is unknown here; keep all, cap at 1024 by random subset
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

    def top(z, score, k):
        return clear(z, score, k, tm)

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        t0 = ctx.elapsed()
        # first call builds the low-fidelity engine
        ev(Z[:64], FID)
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)
            k = max(128, pool.shape[0] // 2)
            o = top(z, best, k)
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # extra low-fi steps on the 128 survivors until switch time
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
        pool = pad(pool)
    else:
        pool = Z[:256]
        pool = pad(pool)

    # full fidelity: re-rank, then 64 survivors
    f, _ = ev(pool, 50)
    o = top(pool, f, 64)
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

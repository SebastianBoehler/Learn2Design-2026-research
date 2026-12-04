"""R5 trendrace: BASE (steered-r14) whose low-fi halving ranks rows by an extrapolated learning curve, not best-so-far.

R2 ffhand (b020): cutting after a 6-step full-fidelity audition sent 5/13 runs to shallower valleys; starts that end
deep show it only after tens of steps. BASE's halving ranks by the best low-fi value within the 50-step rung, so a row
still descending steeply loses to one that already sits on a plateau. Learning-curve-aware early stopping (Domhan et
al. 2015; freeze-thaw BO, Swersky et al. 2014) ranks by a predicted later value instead. Here, per row, the rung's
curve is extrapolated linearly by G more rung-halves: score = min(best, f_end + G * (f_end - f_mid)), with f_end and
f_mid the mean of the last and middle WIN steps. Everything else is BASE call for call (same evaluations); only the
order at each 1024 -> 512 -> 256 -> 128 cut changes. The full-fidelity re-rank to 64 is unchanged.
Basin-selection mechanism tested: survivors chosen by descent momentum keep starts that are slower but headed into
deeper basins. Judged by valley changes to deeper basins at 1200 s.
"""
import numpy as np

G, WIN = 1.0, 5


def projected(best, hist):
    """Rows' predicted value one more rung-half ahead from the rung's low-fi curve (hist: list of (n,) arrays)."""
    if len(hist) < 4 * WIN:
        return best
    H = np.asarray(hist, float)
    mid = len(H) // 2
    f_end = H[-WIN:].mean(0)
    f_mid = H[mid - WIN // 2: mid - WIN // 2 + WIN].mean(0)
    return np.minimum(best, f_end + G * (f_end - f_mid))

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
        hist = []
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            hist.append(f)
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
        return z, (projected(best, hist) if freeze and fid < 50 else best), bz, m, v

    def top(z, score, k):
        o = np.argsort(score)[:k]
        return o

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

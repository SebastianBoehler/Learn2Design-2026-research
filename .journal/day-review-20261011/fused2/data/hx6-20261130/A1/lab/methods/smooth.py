"""i008 smooth: BASE (steered-r14) whose low-fi race ranks on a Gaussian-smoothed merit (graduated optimisation).

Objective-shaping. BASE races 1024 transplants on the 10-frequency merit and keeps the half with the lowest MINIMUM
merit seen in each 50-step rung, a rule that rewards rows already sitting in a narrow, well-polished dip. Graduated
optimisation (Gaussian homotopy) instead descends and ranks on F_sigma(z) = E[f(z + sigma*eps)], which fills narrow
dips and keeps the broad, deep valleys; sigma is then annealed to 0 so the survivors are polished on the true merit.
Single-loop estimator: each race step evaluates one perturbed copy z + sigma*eps (non-tuning keys only; BASE freezes
tunings in the race), takes the Adam step from z with that gradient, and the rung ranks rows by the median of their
last 20 perturbed merits (median: robust to the odd infeasible probe). Schedule: rung 1024->512 sigma 0.20, rung
512->256 sigma 0.10, rung 256->128 and the extra low-fi polish sigma 0 with BASE's min-merit rank. Same evaluation
count as BASE; everything from the full-fi re-rank on is BASE.
"""
import numpy as np

SIGMAS = (0.20, 0.10)  # per rung; later rungs 0
TAIL = 20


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

    def race(z, steps, fid, freeze, lr, sigma=0.0):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        hist = []
        for s in range(1, steps + 1):
            if sigma > 0:
                eps = ctx.rng.standard_normal(z.shape) * sigma
                eps[:, tm] = 0.0
                f, g = ev(np.clip(z + eps, -14, 14), fid)
                hist.append(f)
            else:
                f, g = ev(z, fid)
            best = np.minimum(best, f)
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        if sigma > 0 and hist:
            H = np.asarray(hist[-TAIL:])
            return z, np.median(H, axis=0), best, float(np.mean(H >= ctx.MERIT_OFFSET))
        return z, best, best, 0.0

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        r = 0
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            sigma = SIGMAS[r] if r < len(SIGMAS) else 0.0
            z, score, best, infe = race(pool, 50, FID, True, 0.1, sigma)
            k = max(128, pool.shape[0] // 2)
            o = np.argsort(score)[:k]
            # overlap of the smoothed cut with BASE's min-merit cut on the same rows
            ob = set(np.argsort(best)[:k].tolist())
            pool = z[o]
            ctx.log("rung", pool.shape[0], "sigma", sigma, "best min", float(np.min(best)),
                    "best smooth", float(np.min(score)), "probe infeasible", round(infe, 3),
                    "overlap with min-cut", round(len(ob & set(o.tolist())) / k, 3))
            r += 1
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _, _, _ = race(pool, 40, FID, True, 0.06)
        pool = pad(pool)
    else:
        pool = pad(Z[:256])

    # full fidelity: re-rank, then 64 survivors (BASE)
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:64]
    pool = pool[o]
    ctx.log("rerank best", float(f[o[0]]), "top64 median", float(np.median(f[o])))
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

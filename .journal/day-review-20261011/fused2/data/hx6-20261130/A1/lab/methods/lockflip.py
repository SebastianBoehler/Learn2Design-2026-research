"""i002 lockflip: BASE (steered-r14) with basin hopping by cavity lock-point flips in the low-fi polish window.

Power-route basins (lab atlas, `share` criterion) are set by where the carrier resonates. Under the Finesse tuning
convention (360 deg = one wavelength of displacement, reflection phase 2*phi), shifting one mirror/beamsplitter tuning
by 90 deg toggles the carrier between resonant and anti-resonant in the cavity that mirror closes: a discrete route
change (cf. signal recycling vs resonant sideband extraction). BASE never makes such moves: the low-fi race freezes
tunings and the full-fi Adam moves them at 0.3x lr.

After BASE's halving to 128 survivors, each generation spawns children from the top-64 parents with 1-2 random tunings
shifted by +-90 deg (wrapped by 360 deg, a whole period). Children start worse than their polished parents, so they
grow in a protected nursery (age-layered, ALPS-style) for AGE blocks before they compete with the pool. At the
switch time the pool and the nursery all go into BASE's full-fidelity re-rank, so the real merit picks the 64 rows.
Everything else is BASE.
"""
import numpy as np

NKID, AGE, SHIFT = 64, 2, 90.0


def flip_children(Z, n, ctx, rng):
    """n children of the first n rows of Z (ranked best first) with 1-2 tunings shifted by +-SHIFT degrees."""
    tm = np.flatnonzero(np.asarray(ctx.tuning_mask, bool))
    P = Z[np.arange(n) % Z.shape[0]].copy()
    if tm.size == 0:
        return P
    X = np.asarray(ctx.to_x(P), float)
    lo, hi = float(np.min(ctx.lb[tm])), float(np.max(ctx.ub[tm]))
    for i in range(n):
        k = 1 if rng.random() < 0.6 or tm.size < 2 else 2
        for j in rng.choice(tm, size=k, replace=False):
            x = X[i, j] + SHIFT * (1.0 if rng.random() < 0.5 else -1.0)
            if x > hi:
                x -= 360.0
            if x < lo:
                x += 360.0
            X[i, j] = x
    span = ctx.ub - ctx.lb
    X = np.clip(X, ctx.lb + 1e-6 * span, ctx.ub - 1e-6 * span)
    return np.clip(np.nan_to_num(np.asarray(ctx.to_z(X), float)), -14, 14)


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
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

    def race(z, steps, fid, freeze, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, True, 0.1)
            o = np.argsort(best)[:max(128, pool.shape[0] // 2)]
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # pool ranked best first. Polish blocks with a lock-flip nursery until switch time.
        npool = pool.shape[0]
        nurs = np.zeros((0, pool.shape[1])); age = np.zeros(0, int)
        gen = 0
        while ctx.elapsed() < t_switch - 15 and npool >= 64:
            if nurs.shape[0] < NKID:
                try:
                    kids = flip_children(pool, NKID - nurs.shape[0], ctx, ctx.rng)
                    nurs = np.concatenate([nurs, kids], 0)
                    age = np.concatenate([age, np.zeros(kids.shape[0], int)])
                except Exception as e:  # noqa: BLE001  fall back to BASE's polish
                    ctx.log("flip failed", repr(e))
            both = np.concatenate([pool, nurs], 0)
            z, best = race(both, 40, FID, True, 0.06)
            pool, pb = z[:npool], best[:npool]
            nurs, nb = z[npool:], best[npool:]
            age = age + 1
            ripe = age >= AGE
            cand = np.concatenate([pool, nurs[ripe]], 0)
            cb = np.concatenate([pb, nb[ripe]])
            o = np.argsort(cb)[:npool]
            entered = int(np.sum(o >= npool))
            pool = cand[o]
            nurs, age = nurs[~ripe], age[~ripe]
            gen += 1
            ctx.log("fgen", gen, "ripe", int(ripe.sum()), "entered", entered, "best", float(cb[o[0]]),
                    "top8 kids", int(np.sum(o[:8] >= npool)), "nursery best", float(np.min(nb)) if nb.size else None)
        pool = pad(np.concatenate([pool, nurs], 0))
    else:
        pool = pad(Z[:256])

    # full fidelity: re-rank, then 64 survivors (BASE)
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:64]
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

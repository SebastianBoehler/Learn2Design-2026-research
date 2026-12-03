import numpy as np

# topoflip (HX6 B2 i002): BASE steered-r14 plus structural flips in its full-fidelity phase. At FLIP_AT fractions of
# that phase the worst N_FLIP of the 64 chains are replaced by copies of the best N_FLIP chains, each with one
# near-binary mirror reflectivity swung to the opposite bound (u -> 1-u). The mirror is chosen by a linearised
# "topological derivative": predicted change df ~ (df/du) * (1 - 2u), with df/du = (df/dz) / (u (1-u)) from the
# same full-fidelity gradient; the best predicted flip per parent for half of the children, a random one of its
# three best for the rest. Children inherit the parent's Adam state. Nothing else differs from BASE.
FLIP_AT = (0.10, 0.30, 0.50)
N_FLIP = 16
ZBIN = 3.0


def flip_event(ctx, pool, f, g, m, v):
    refl = np.array([k == "reflectivity" for k in ctx.kinds])
    if not refl.any():
        return pool, m, v
    z = np.clip(pool, -30, 30)
    u = 1.0 / (1.0 + np.exp(-z))
    dfdu = g / np.maximum(u * (1.0 - u), 1e-300)
    pred = dfdu * (1.0 - 2.0 * u)
    ok = refl[None, :] & (np.abs(pool) >= ZBIN) & np.isfinite(pred)
    pred = np.where(ok, pred, np.inf)
    order = np.argsort(f)
    parents, worst = order[:N_FLIP], order[::-1][:N_FLIP]
    pool, m, v = pool.copy(), m.copy(), v.copy()
    n = 0
    for c, (p, w) in enumerate(zip(parents, worst)):
        cand = np.argsort(pred[p])[:3]
        cand = cand[np.isfinite(pred[p, cand])]
        if not len(cand) or p == w:
            continue
        j = cand[0] if c % 2 == 0 else cand[ctx.rng.integers(len(cand))]
        child = pool[p].copy()
        child[j] = -child[j]
        pool[w], m[w], v[w] = child, m[p], v[p]
        n += 1
    ctx.log("flip event", n, "children; parent best", float(np.min(f)))
    return pool, m, v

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
    events = list(FLIP_AT)
    while True:
        s += 1
        f, g = ev(pool, 50)
        if events and (ctx.elapsed() - tstart) / dur >= events[0]:
            events.pop(0)
            pool, m, v = flip_event(ctx, pool, f, g, m, v)
            continue
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

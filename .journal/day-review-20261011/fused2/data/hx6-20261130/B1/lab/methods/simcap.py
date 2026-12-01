"""HX6 B1 simcap: shortrung, with the race pool chosen by donor-target structural similarity instead of at random:
the 640 library donors whose topology string matches the target best, 128 fresh starts, 256 deep donors.

Hypothesis. A positional transplant keeps more of a donor's working design when the donor's topology resembles the
target (LP1: structure-only features carry most of the start-fit signal), so a similarity-chosen pool holds more
starts that can reach deep valleys on the target. Base frame below is shortrung:

shortrung: ddes with 30 instead of 50 low-fi steps per race rung (1024 -> 512 -> 256 -> 128).

Hypothesis. Starts that end deep separate from the rest within ~30 low-fi steps, so the shorter rungs keep the
race's valley choice while full fidelity starts ~50 s earlier. Base frame below is ddes:

ddes (deepdonors + early switch): full fidelity as soon as the 10-point race reaches 128 survivors
(BASE's extra low-fi drift steps dropped; i002 showed the 5-point grid costs valleys, so the grid stays at 10).
Otherwise identical to deepdonors: BASE's racing, with 256 of its 1024 random starts replaced by transplants of the deepest
post-November run-best designs (HX5 training set, all four quarter turns; screen/confirm/R4 orbits excluded there).

Hypothesis. lib-v5 donors are mostly short-run designs; the harvested run bests come from longer searches and sit
in deeper basins (median -0.46 vs -0.41, top decile -0.66). Their lock patterns and routings, transplanted, give the
race starts in deeper valleys than the library offers, so the race's survivors (chosen by 50 low-fi steps, unchanged)
end in deeper basins. Everything else is BASE's.
"""
N_DEEP = 256
RUNG_STEPS = 30  # BASE: 50


def prepare(train):
    runs = [e for e in train if e.get("kind") == "run" and e.get("kv")]
    runs.sort(key=lambda e: float(e["loss"]))
    return [dict(kv=e["kv"], loss=float(e["loss"]), topology=e.get("topology")) for e in runs]


import numpy as np

N_SIM, N_FRESH = 640, 128


def topo_match(a, b):
    a, b = str(a or ""), str(b or "")
    if not a or len(a) != len(b):
        return 0.0
    return sum(x == y for x, y in zip(a, b)) / len(a)


def similar_cap(ctx, n):
    """1024 race rows: the N_SIM library donors whose topology string matches the target best (ties random),
    N_FRESH random fresh starts, then random library rows to fill (the deep-donor block replaces the last 256)."""
    n_lib = len(ctx.library)
    sim = np.array([topo_match(e.get("topology"), ctx.topology) for e in ctx.library]) + 1e-6 * ctx.rng.random(n_lib)
    top = list(np.argsort(-sim)[:N_SIM])
    fresh = list(range(n_lib, n))
    fresh = list(ctx.rng.permutation(fresh)[:N_FRESH]) if fresh else []
    used = set(top) | set(fresh)
    rest = [i for i in ctx.rng.permutation(n_lib) if i not in used]
    idx = (top + fresh + rest)[:1024]
    ctx.log("similar cap: match top", round(float(np.sort(sim)[-1]), 3), "640th", round(float(sim[top[-1]]), 3),
            "median", round(float(np.median(sim)), 3))
    return np.array(idx, dtype=int)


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
        idx = similar_cap(ctx, n)
        Z = Z[idx]
    deep = []
    for e in (ctx.prepared or []):
        if e.get("topology") == ctx.topology:
            continue
        try:
            x = np.asarray(ctx.transplant(e), float)
        except Exception:
            continue
        if x.shape == lb.shape and np.all(np.isfinite(x)):
            deep.append(x)
        if len(deep) >= N_DEEP:
            break
    if deep:
        XD = np.clip(np.array(deep), lb + 1e-6 * span, ub - 1e-6 * span)
        ZD = np.nan_to_num(np.clip(np.asarray(ctx.to_z(XD), float), -14, 14))
        k = min(len(ZD), Z.shape[0] // 4)
        Z = np.concatenate([Z[:Z.shape[0] - k], ZD[:k]], 0)
        ctx.log("deepdonors", k, "of", Z.shape[0])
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
            z, best, bz, m, v = race(pool, RUNG_STEPS, FID, True, 0.1)
            k = max(128, pool.shape[0] // 2)
            o = top(z, best, k)
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # extra low-fi steps on the 128 survivors until switch time
        while False:  # no extra low-fi drift steps: full fidelity at 128 survivors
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

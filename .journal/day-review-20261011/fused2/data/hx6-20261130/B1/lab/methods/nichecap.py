"""HX6 B1 nichecap: ddes, with the race pool cut from 1024 to 512 by round-robin over donor power-route niches.

Hypothesis. Basin coverage, not start count, decides which valley the race finds. A 512-row pool that keeps every
niche (ST1 donor diagnostics: legs > 1 MW / > 3 MW, series chains, hard limits, lock fraction; fresh and deep donors
as their own niches) halves the first rung (~35 s saved) and moves full fidelity earlier, while it keeps BASE-level
valley choice. Base frame below is ddes:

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


def prepare(train):
    runs = [e for e in train if e.get("kind") == "run" and e.get("kv")]
    runs.sort(key=lambda e: float(e["loss"]))
    return [dict(kv=e["kv"], loss=float(e["loss"]), topology=e.get("topology")) for e in runs]


import numpy as np

N_CAP = 512
DESC = ("legs_gt1MW", "legs_gt3MW", "series3", "n_hard_at_limit", "lock_frac")


def niche_key(row, cols):
    if row is None:
        return ("nodiag",)
    v = dict(zip(cols, row))
    try:
        return (int(v["legs_gt1MW"]), int(v["legs_gt3MW"]), int(v["series3"]), min(int(v["n_hard_at_limit"]), 2),
                int(round(4 * float(v["lock_frac"]))))
    except (KeyError, TypeError, ValueError):
        return ("nodiag",)


def niche_cap(ctx, Z, origin, k_deep):
    """Cut the race pool to N_CAP rows by round-robin over power-route niches of the donors (ST1 diagnostics on the
    donor's own topology), so every niche keeps starts while the first rung costs half as much."""
    n_rows = Z.shape[0]
    if n_rows <= N_CAP:
        return Z
    k_deep = int(k_deep or 0)
    origin = list(origin)[:n_rows - k_deep] + [-1] * k_deep
    origin += [-2] * (n_rows - len(origin))
    try:
        diag, cols = ctx.donor_diag, tuple(ctx.diag_cols)
    except AttributeError:
        diag, cols = None, ()
    n_lib = len(ctx.library)
    groups = {}
    for i, o in enumerate(origin):
        if o == -1:
            key = ("deep",)
        elif o == -2:
            key = ("other",)
        elif o >= n_lib:
            key = ("fresh",)
        else:
            key = niche_key(diag[o] if diag is not None and o < len(diag) else None, cols)
        groups.setdefault(key, []).append(i)
    keys = list(groups)
    order = ctx.rng.permutation(len(keys))
    lists = [list(ctx.rng.permutation(groups[keys[j]])) for j in order]
    pick = []
    while len(pick) < N_CAP:
        for L in lists:
            if L and len(pick) < N_CAP:
                pick.append(int(L.pop()))
    ctx.log("niche cap", len(keys), "niches ->", len(pick), "rows")
    return Z[np.array(sorted(pick))]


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
    Z = niche_cap(ctx, Z, list(idx) if n > 1024 else list(range(min(n, Z.shape[0]))), len(deep) and k)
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

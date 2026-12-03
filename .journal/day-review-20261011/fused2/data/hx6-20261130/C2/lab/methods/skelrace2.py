"""skelrace2 (round 2, dose test of i001): skeleton phase from 256 survivors (128 parents) and switch at 0.65 of
the phase instead of 0.5. Otherwise identical to skelrace.

skelrace: BASE's low-fidelity race, but the time BASE spends on extra low-fi steps for the 128 survivors goes to a
memetic skeleton search (HX6 C2, round 1).

Why: deep designs sit on bounds (walls/open mirrors, 4 km spaces, 0/200 W lasers, 10 g/200 kg masses) where the
sigmoid chart has no gradient, so Adam never changes the skeleton a transplant inherits. DM1/DM2 (Oct 30-31) found
single discrete flips plus a re-solve deepen unfinished designs (-0.12 to -0.18 on designs shallower than -0.5),
and designs at the 0.40 hand-over of a 1,200-s run are unfinished. b10x showed BASE's extra low-fi steps on the 128
survivors buy nothing at 1,200 s, so that time is free.

Schedule: BASE's rungs (50 low-fi steps, halve) until 128 remain. Then generations until the switch time: the best 64
are parents; each gets one child with 1-2 discrete flips (DM1's move set, weighted to mirrors and lengths, which
carried DM1's gains); parents and children take 40 low-fi steps together; a child replaces its parent only when its
best low-fi merit is lower (pairwise, so no lineage gets worse and diversity is kept). Then BASE's full-fidelity
re-rank of parents + last children and BASE's 64-row full-fidelity Adam, unchanged.
"""
import numpy as np

CLASS = dict(mass=(0.01, 200.0), length=(0.1, 4000.0), power=(0.0, 200.0))
KIND_W = dict(reflectivity=0.45, length=0.30, power=0.15, mass=0.10)
COUPLER_R = 0.99
GEN_STEPS = 40
NPAR = 128
SWITCH_FRAC = 0.65


def flip_targets(kind, v, lo, hi):
    """DM1's discrete targets for one value (bounded units)."""
    u = (v - lo) / (hi - lo)
    if kind == "reflectivity":
        t = []
        if u <= 0.999:
            t.append(hi)
        if u >= 1e-3:
            t.append(lo)
        if u < 1e-3 or u > 0.999:
            t.append(min(max(COUPLER_R, lo), hi))
        return t
    a, b = CLASS[kind]
    mid = (v - a) / (b - a)
    return [min(max(b if mid < 0.5 else a, lo), hi)]


def make_children(ctx, Zp, rng):
    """One child per parent row: 1 flip (75 %) or 2 flips on keys drawn by KIND_W."""
    lb, ub = np.asarray(ctx.lb, float), np.asarray(ctx.ub, float)
    span = ub - lb
    kinds = list(ctx.kinds)
    idx = [i for i, k in enumerate(kinds) if k in KIND_W]
    if not idx:
        return Zp.copy()
    w = np.array([KIND_W[kinds[i]] for i in idx], float)
    # equalise per kind so a kind's total weight is KIND_W regardless of how many keys it has
    cnt = {k: sum(1 for i in idx if kinds[i] == k) for k in KIND_W}
    w = w / np.array([cnt[kinds[i]] for i in idx], float)
    w = w / w.sum()
    X = np.asarray(ctx.to_x(Zp), float)
    C = X.copy()
    for r in range(len(C)):
        nflip = 1 if rng.random() < 0.75 else 2
        for i in rng.choice(idx, size=min(nflip, len(idx)), replace=False, p=w):
            t = flip_targets(kinds[i], C[r, i], lb[i], ub[i])
            C[r, i] = t[int(rng.integers(len(t)))]
    C = np.clip(C, lb + 1e-6 * span, ub - 1e-6 * span)
    return np.clip(np.nan_to_num(np.asarray(ctx.to_z(C), float)), -14, 14)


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
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    use_low = ctx.remaining() > 100  # BASE: > 330; lowered so a 300-s smoke exercises this path (screen unchanged)
    FID = 10
    if use_low:
        ev(Z[:64], FID)  # first call builds the low-fidelity engine
        t_switch = ctx.elapsed() + SWITCH_FRAC * ctx.remaining()
        pool = Z
        while pool.shape[0] > 2 * NPAR and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, True, 0.1)
            k = max(2 * NPAR, pool.shape[0] // 2)
            o = np.argsort(best)[:k]
            pool, pbest = z[o], best[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        # memetic skeleton generations on the survivors until switch time
        if pool.shape[0] >= 2 * NPAR and ctx.elapsed() < t_switch - 15:
            o = np.argsort(pbest)[:NPAR]
            par, parb = pool[o], pbest[o]
            kids = make_children(ctx, par, ctx.rng)
            gen, acc = 0, 0
            while ctx.elapsed() < t_switch - 15:
                z, best = race(np.concatenate([par, kids], 0), GEN_STEPS, FID, True, 0.06)
                zp, bp, zc, bc = z[:NPAR], best[:NPAR], z[NPAR:], best[NPAR:]
                win = bc < bp
                par = np.where(win[:, None], zc, zp)
                parb = np.where(win, bc, bp)
                gen += 1; acc += int(win.sum())
                ctx.log("skel gen", gen, "accepted", int(win.sum()), "best", float(np.min(parb)))
                losers = np.where(win[:, None], zp, zc)
                kids = make_children(ctx, par, ctx.rng)
            pool = np.concatenate([par, losers], 0) if gen else np.concatenate([par, kids], 0)
            ctx.log("skel done", gen, "generations", acc, "accepted")
        pool = pad(pool)
    else:
        pool = Z[:256]
        pool = pad(pool)

    # full fidelity (BASE, unchanged): re-rank, then 64 survivors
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

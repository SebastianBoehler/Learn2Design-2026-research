import math

import numpy as np

# FL1 arm AD (docs/research/2026-11-28-fl1-protocol.md): rep2-long (c4e591e3) with per-candidate promotion instead
# of its two global cuts. Every row starts at level 0 (5 frequencies); all rows take one Adam step per round on their
# own level's grid. Every R rounds (a re-ranking point): level-2 rows take that round's step at full fidelity
# (scored) and are capped at CAP by their full-fidelity best; in levels 0 and 1 the best UP share (ceil) by the
# running best on the level's grid moves up one level, the worst CUT share (floor) is dropped, the rest stay.
# When levels 0 and 1 are empty (or at 0.38 of the budget) every row takes one full step, the best CAP stay, and
# the final phase is L4's (25 frequencies, a scored full step every CHECK_K-th step, rep2-long's refresh).
NF = (5, 10, 25)
R, UP, CUT, CAP = 10, 0.25, 0.5, 64
CHECK_K = 10  # as L4: scored-check share of final-phase compute equal to rep2-long's


def rerank(lev, blev, best, up=UP, cut=CUT, cap=CAP):
    """(keep mask, new levels) at a re-ranking point. Levels 0 and 1 rank on blev, level 2 on best (full)."""
    lev = np.asarray(lev)
    keep, new = np.ones(len(lev), bool), lev.copy()
    i2 = np.flatnonzero(lev == 2)
    if len(i2) > cap:
        keep[i2[np.argsort(best[i2], kind="stable")[cap:]]] = False
    for lv in (0, 1):
        idx = np.flatnonzero(lev == lv)
        n = len(idx)
        if n == 0:
            continue
        o = idx[np.argsort(blev[idx], kind="stable")]
        nu, nc = math.ceil(up * n), math.floor(cut * n)
        nc = min(nc, n - nu)
        new[o[:nu]] = lv + 1
        if nc:
            keep[o[n - nc:]] = False
    return keep, new


def force_final(lev, blev, cap=CAP):
    """(keep mask, new levels) when the ladder must end: drop levels 0-1; if level 2 is empty, the best cap rows of
    the highest non-empty level (by blev) become level 2."""
    lev = np.asarray(lev)
    keep, new = lev == 2, lev.copy()
    if not keep.any() and len(lev):
        top = lev.max()
        idx = np.flatnonzero(lev == top)
        sel = idx[np.argsort(blev[idx], kind="stable")[:cap]]
        keep[sel] = True
        new[sel] = 2
    return keep, new


def final_nf(k, use_low, remaining):
    return NF[2] if use_low and (k % CHECK_K != 0) and remaining > 30.0 else None


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    n = z.shape[0]
    lev = np.zeros(n, int)
    best = np.full(n, 1e9)   # full-fidelity running best
    blev = np.full(n, 1e9)   # running best on the row's current level grid

    use_low = True
    compiled = set()

    def lowfi(zz, nf):
        if nf not in compiled:
            tc = ctx.elapsed()
            out = ctx.eval_z_lowfi(zz, nf)
            compiled.add(nf)
            ctx.log("lowfi", nf, "compile seconds", round(ctx.elapsed() - tc, 1))
            return out
        return ctx.eval_z_lowfi(zz, nf)

    try:
        lowfi(z[:64], NF[0])
    except Exception:
        use_low = False

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step(grids):
        """One Adam step of every row; grids[l] is level l's grid (None: full fidelity, scored)."""
        nonlocal z, m, v, s, best, blev
        s += 1
        f, g = np.full(z.shape[0], 1e9), np.zeros_like(z)
        for lv in (0, 1, 2):
            idx = np.flatnonzero(lev == lv)
            for i in range(0, len(idx), 64):
                j = idx[i:i + 64]
                nf = grids[lv] if use_low else None
                fj, gj = lowfi(z[j], nf) if nf is not None else ctx.eval_z(z[j])
                f[j] = np.where(np.isfinite(fj), fj, 1e9)
                g[j] = np.nan_to_num(np.asarray(gj))
                if nf is None:
                    best[j] = np.minimum(best[j], f[j])
        blev = np.minimum(blev, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)

    def apply(keep_, new_):
        nonlocal z, m, v, best, blev, lev
        moved = new_ != lev
        blev = np.where(moved, 1e9, blev)
        z, m, v, best, blev, lev = z[keep_], m[keep_], v[keep_], best[keep_], blev[keep_], new_[keep_]

    rnd = 0
    while (lev < 2).any():
        if ctx.elapsed() > T0 + 0.38 * total:
            apply(*force_final(lev, blev))
            break
        rnd += 1
        check = rnd % R == 0
        step((NF[0], NF[1], None if check else NF[2]))
        if check:
            apply(*rerank(lev, blev, best))
            ctx.log("rerank", rnd, "levels", [int((lev == i).sum()) for i in (0, 1, 2)], "best", float(best.min()),
                    "t", round(ctx.elapsed() - T0, 1))
    step((None, None, None))
    o = np.argsort(best, kind="stable")[:CAP]
    sel = np.zeros(len(lev), bool)
    sel[o] = True
    apply(sel, lev)
    ctx.log("cut to 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step((None, None, final_nf(k, use_low, ctx.remaining())))
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            blev[bad] = 1e9
            ctx.log("refresh", float(best.min()), "k", k)

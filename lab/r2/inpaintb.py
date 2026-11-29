"""R3 inpaintb: BASE (steered-r14) whose random 1024-start cap swaps 128 rows for donor-conditioned inpaintings.

R2 ffhand (b020) showed the ff-audition frame selects shallower basins (5/13 valley changes, all shallower), so this
puts lab/r2/inpaint.py's repair into BASE's own frame, which is otherwise unchanged call for call (same 1024 rows, same
low-fi race, re-rank, descent). The 128 base rows are the cap's library rows whose donors have the lowest own loss
(lib-v5 `loss`, known offline); each key where the donor's cell/port letters differ from the target's takes the value
of the lowest-loss donor in the cap that matches the target at all of the key's positions (and has the key). The 128
inpainted rows replace the last 128 rows of the random cap (a random subset), so pool size and race cost match BASE.
Basin-selection mechanism tested: recombination conditioned on topology agreement (a donor mosaic) seeds valleys no
single donor reaches, and BASE's 50-step low-fi race decides whether they survive. Judged at 1200 s with lab basins.
"""
import re

import numpy as np

INP = 128
INTERIOR = tuple(f"{r}{c}" for r in "123" for c in "123")
BOUNDARY = ("01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43")
SLOT = {p: i for i, p in enumerate(INTERIOR + BOUNDARY)}


def positions(key):
    """Topology-string slots a parameter key refers to (its 2-digit coordinates)."""
    name = key.split("|", 1)[0]
    return tuple(sorted({SLOT[p] for p in re.findall(r"(?<=[a-z])(\d\d)", name) if p in SLOT}))


def letters(topology):
    t = str(topology).replace("-", "")
    return t if len(t) == len(SLOT) else None


def inpaint(X, order, lib_idx, donors, keys, target, kv_has, n_rows):
    """The first n_rows library rows of `order`, each mismatched key replaced by that key's value in the first row of
    `order` whose donor matches the target at all of the key's positions (and has the key).
    lib_idx[i]: library index of row i (-1 for fresh). donors[j]: topology letters of library entry j (or None)."""
    tl = letters(target)
    if tl is None:
        return np.zeros((0, X.shape[1])), []
    pos = [positions(k) for k in keys]
    lib_rows = [i for i in order if lib_idx[i] >= 0 and donors[lib_idx[i]] is not None]

    def fits(i, k):
        d = donors[lib_idx[i]]
        return all(d[p] == tl[p] for p in pos[k])

    fill = {}
    for k in range(len(keys)):
        if pos[k]:
            fill[k] = next((j for j in lib_rows if kv_has(lib_idx[j], k) and fits(j, k)), None)
    out, changed = [], []
    for i in lib_rows[:n_rows]:
        x, n = X[i].copy(), 0
        for k, j in fill.items():
            if j is not None and j != i and not fits(i, k):
                x[k], n = X[j, k], n + 1
        out.append(x); changed.append(n)
    return np.array(out).reshape(-1, X.shape[1]), changed


def swap_in_inpainted(ctx, Z, idx, lb, ub, span):
    nlib = len(ctx.library)
    lib_idx = np.where(idx < nlib, idx, -1)
    donors = [letters(e.get("topology")) for e in ctx.library]
    keys = list(ctx.keys)
    loss = np.array([float(ctx.library[e].get("loss", 0.0)) if e >= 0 else np.inf for e in lib_idx])
    order = [int(i) for i in np.argsort(loss, kind="stable") if lib_idx[i] >= 0]
    kvsets = {}

    def kv_has(e, k):
        if e not in kvsets:
            kvsets[e] = set(ctx.library[e]["kv"])
        return keys[k] in kvsets[e]
    X = np.clip(np.asarray(ctx.to_x(Z), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Xi, changed = inpaint(X, order, lib_idx, donors, keys, ctx.topology, kv_has, INP)
    ctx.log("inpaintb rows", len(changed), "keys changed median", float(np.median(changed)) if changed else 0.0)
    if len(Xi):
        Z = Z.copy()
        Z[Z.shape[0] - len(Xi):] = np.nan_to_num(np.clip(np.asarray(ctx.to_z(Xi), float), -14, 14))
    return Z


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
    idx = np.arange(n)
    if n > 1024:
        idx = ctx.rng.choice(n, 1024, replace=False)
        Z = Z[idx]
    Z = swap_in_inpainted(ctx, Z, idx, lb, ub, span)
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
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

"""R3 inpaint: ffhand plus donor-conditioned inpainting of each top transplant's mismatched cells.

GM1 (docs/research/2026-11-29-gm1-result.md): whole generated designs start shallower than transplants; the suggested
next step is to keep a good transplant and regenerate only what does not fit. A positional transplant copies donor
values key by key; where the donor's cell or port letter differs from the target's at a key's positions, the copied
value belongs to a different component. Light inpainting (no model): for each of the INP best auditioned transplants,
every such mismatched key takes the value of the best-auditioned donor that matches the target at ALL of that key's
positions (and has the key); keys no audited donor matches keep their value. The inpainted rows get the same
full-fidelity audition and compete with the originals for the KEEP survivors; then BASE's low-fi race as in ffhand.
Positions of a key = the 2-digit cell/port coordinates in its name (centerRC, boundaryRC, mRC, m<face>RC, length
pairs), mapped to the topology string (9 interior cells 11..33, then ports 01 02 03 10 14 20 24 30 34 41 42 43).
Basin-selection mechanism tested: recombination conditioned on topology agreement (a mosaic of donors) creates starts
in valleys no single donor reaches; judged by valley changes to deeper basins at 1200 s, not only 300-s depth.
"""
import re

import numpy as np

AUD_STEPS, KEEP, CAP, FID, INP = 6, 256, 1024, 10, 128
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

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.clip(np.asarray(ctx.transplant_all(), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    nlib = len(ctx.library)
    idx = np.arange(Z.shape[0])
    if Z.shape[0] > CAP:
        idx = ctx.rng.choice(Z.shape[0], CAP, replace=False)
        Z = Z[idx]
    lib_idx = np.where(idx < nlib, idx, -1)
    donors = [letters(e.get("topology")) for e in ctx.library]
    keys = list(ctx.keys)
    kvsets = {}

    def kv_has(e, k):
        if e not in kvsets:
            kvsets[e] = set(ctx.library[e]["kv"])
        return keys[k] in kvsets[e]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0) if r else A

    def ev(z, fid):
        f, g = ctx.eval_z(z) if fid >= 50 else ctx.eval_z_lowfi(z, fid)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def race(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    n0 = Z.shape[0]
    Z = pad(Z)
    lib_idx = np.concatenate([lib_idx, np.full(Z.shape[0] - n0, -1)])
    z, best = race(Z, AUD_STEPS, 50, 0.1)
    order = [int(i) for i in np.argsort(best) if i < n0]
    Xa = np.clip(np.asarray(ctx.to_x(Z), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Xi, changed = inpaint(Xa, order, lib_idx, donors, keys, ctx.topology, kv_has, INP)
    ctx.log("inpaint rows", len(changed), "keys changed median", float(np.median(changed)) if changed else 0.0)
    if len(Xi):
        Zi = pad(np.nan_to_num(np.clip(np.asarray(ctx.to_z(Xi), float), -14, 14)))
        zi, bi = race(Zi, AUD_STEPS, 50, 0.1)
        z, best = np.concatenate([z, zi], 0), np.concatenate([best, bi])
    pool = z[np.argsort(best)[:KEEP]]
    ctx.log("ff audition", Z.shape[0], "->", pool.shape[0], float(np.min(best)))

    if ctx.remaining() > 330:
        ev(pool[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, 0.1)
            pool = z[np.argsort(best)[:max(128, pool.shape[0] // 2)]]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _ = race(pool, 40, FID, 0.06)
        pool = pad(pool)

    f, _ = ev(pool, 50)
    pool = pool[np.argsort(f)[:64]]
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart, dur, s = ctx.elapsed(), max(ctx.remaining(), 1.0), 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        lr = 0.12 * (1 - min((ctx.elapsed() - tstart) / dur, 1.0)) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

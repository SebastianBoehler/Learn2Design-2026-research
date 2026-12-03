"""splice-memetic: BASE (steered-r14) whose 128-survivor low-fi polish becomes a memetic GA with cut-and-splice
lattice crossover (Deaven & Ho 1995) of relaxed survivors; everything else is BASE byte for byte."""
import re

import numpy as np

def cells(keys):
    """(row, col) of each parameter's lattice cell: the first two digits of its component name."""
    rc = np.zeros((len(keys), 2))
    for i, k in enumerate(keys):
        d = re.findall(r"\d", str(k).split("|")[0])
        rc[i] = (int(d[0]), int(d[1])) if len(d) >= 2 else (np.nan, np.nan)
    return rc


def splice(a, b, rc, rng):
    """Child of rows a, b: a's parameters on one side of a random lattice cut, b's on the other."""
    ok = np.isfinite(rc[:, 0])
    dirs = np.array([[1, 0], [0, 1], [1, 1], [1, -1]], float)
    for _ in range(8):
        p = rc[ok] @ dirs[rng.integers(4)]
        vals = np.unique(p)
        if len(vals) < 2:
            continue
        j = rng.integers(len(vals) - 1)
        thr = 0.5 * (vals[j] + vals[j + 1])
        side = np.zeros(len(a), bool)
        side[np.where(ok)[0]] = p > thr if rng.random() < 0.5 else p < thr
        c = a.copy(); c[side] = b[side]
        return c
    return a.copy()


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

    RC = cells(ctx.keys)

    def breed(pool, best, lin, age, nid):
        n = pool.shape[0]; q = n // 4
        o = np.argsort(best)
        par = o[: n // 2]
        old = [i for i in o[::-1] if age[i] >= 2 and i not in set(par)][:q]
        nb = 0
        for i in old:
            a = par[ctx.rng.integers(len(par))]
            mates = [j for j in par if lin[j] != lin[a]]
            if not mates:
                continue
            b = mates[ctx.rng.integers(len(mates))]
            pool[i] = splice(pool[a], pool[b], RC, ctx.rng)
            lin[i] = nid; nid += 1; age[i] = 0; nb += 1
        return pool, lin, age, nid, nb

    LIN = None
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
        # memetic phase (the only change): BASE polishes the 128 survivors with extra low-fi steps until switch
        # time; here each 40-step generation replaces the worst quarter (older than one generation) with
        # cut-and-splice children of the top half (Deaven-Ho), then relaxes them in the same race.
        N0 = pool.shape[0]; lin = np.arange(N0); age = np.full(pool.shape[0], 9); nid = pool.shape[0]; gen = 0; born = 0
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
            age += 1
            if ctx.elapsed() < t_switch - 35:
                pool, lin, age, nid, nb = breed(pool, best, lin, age, nid)
                born += nb; gen += 1
        ctx.log("memetic", gen, born, int((lin >= N0).sum()))
        LIN = lin >= N0
        pool = pad(pool)
    else:
        pool = Z[:256]
        pool = pad(pool)

    # full fidelity: re-rank, then 64 survivors
    f, _ = ev(pool, 50)
    o = top(pool, f, 64)
    pool = pool[o]
    if LIN is not None:
        ctx.log("memetic children in full-fi top64", int(sum(1 for i in o if i < len(LIN) and LIN[i])),
                "best child", float(min([f[i] for i in range(len(LIN)) if LIN[i]], default=np.inf)),
                "best", float(np.min(f)))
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

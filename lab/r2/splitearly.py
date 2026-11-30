"""R9 splitearly: split (i042) whose NE early rows leave the race after its FIRST 50-step rung (1024 -> 512, ~130 s)
instead of after the last one; their full-fidelity steps interleave with the remaining rungs and BASE's extra low-fi
steps; the hand-over quota (NE early + best 64 - NE late) is split's.

split (b045): 1200 s deeper on 11/12 with valley changes leaning deeper (7/2) but only -0.029 at 300 s, because its
early rows switch at ~210 s. fastrung (b043) showed rungs shorter than 50 steps move valleys (4 deeper / 7 shallower), so
the early switch comes from leaving the race sooner, not from shorter rungs. The late rows keep a 50-step race (480 ->
240 -> 128) plus BASE's extra steps.
Mechanism tested: earlier full-fidelity depth for a quota of rows that already showed 50 steps of evidence, without
touching the long race that picks the valley. Judged at 300 s (toward b10x's -0.089) and 1200 s (split's lean).
"""
import numpy as np

NE, ES = 32, 20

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

    E = None

    def early(E, me, ve, se, te0, t_end):
        """ES full-fidelity descent steps on the early rows (BASE's descent rule)."""
        for _ in range(ES):
            se += 1
            f, g = ev(E, 50)
            lr = 0.12 * (1 - min((ctx.elapsed() - te0) / max(t_end - te0, 1.0), 1.0)) + 0.015
            me, ve, d = ctx.adam(me, ve, g, se)
            step = lr * d
            step[:, tm] *= 0.3
            E = np.clip(E - step, -14, 14)
        return E, me, ve, se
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
            if E is None and pool.shape[0] >= NE + 128:
                E, pool = pool[:NE], pool[NE:]
                me = np.zeros_like(E); ve = np.zeros_like(E)
                se, te0 = 0, ctx.elapsed()
                ctx.log("split early: early", E.shape[0], "late", pool.shape[0])
            elif E is not None:
                E, me, ve, se = early(E, me, ve, se, te0, t_switch)
        # split: the best NE survivors descend at full fidelity now; the rest keep BASE's extra low-fi steps
        if E is None and pool.shape[0] >= NE + 64:
            E, pool = pool[:NE], pool[NE:]
            me = np.zeros_like(E); ve = np.zeros_like(E)
            se, te0 = 0, ctx.elapsed()
            ctx.log("split: early", E.shape[0], "late", pool.shape[0])
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
            if E is not None:
                E, me, ve, se = early(E, me, ve, se, te0, t_switch)
        pool = pad(pool)
    else:
        pool = Z[:256]
        pool = pad(pool)

    # full fidelity: re-rank, then 64 survivors (split: all early rows + the best of the late rows)
    f, _ = ev(pool, 50)
    if E is None:
        o = top(pool, f, 64)
        pool = pool[o]
    else:
        pool = np.concatenate([E, pool[top(pool, f, 64 - E.shape[0])]], 0)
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

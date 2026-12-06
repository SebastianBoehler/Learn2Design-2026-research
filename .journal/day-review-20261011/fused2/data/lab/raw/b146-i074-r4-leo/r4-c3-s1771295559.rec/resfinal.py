"""R23 resfinal (Dec 6, last iteration): resprotect (a quarter of each low-fi cut kept at random from the cut half)
plus ressign (single resonance-side-flip siblings of the top 64 rows after the race). Both parents were deeper than
BASE at 4 h (resprotect -0.047; ressign -0.043, -0.040); run with lib-v6 via --flags "--library assets/lib-v6.json".
kept slots go to random rows from the half being cut (three quarters by score as before). Approach review (both
reviewers): learning-curve crossings at the step-150 cut can eliminate eventual winners (replay: winner ranked 32nd at
step 100); reskeep256's edge over resfull may come from admitting late bloomers.
resfull replicated on Leonardo (b110 -0.037, b116 -0.060 vs three BASE runs), gain mostly polish. resfull/resb docstring follows.

R12 resb: BASE (global40) whose 1024-start cap is 512 random starts plus their 512 resonance-completed siblings
(every tuning written to resonance at the bound with its sign kept, ctx.resonate; R1 ffres's completion rule).

PF0/PZ1/PF1: locks must sit at the bound and carry most of a transplant's value; lib-v5 transplants have ~0.71 of their
tunings locked, and a positional transplant can leave a donor's lock on a key that belongs to another component.
ffres tested completion only inside the full-fidelity frame (level at 1200 s); here the frame is BASE's, call for call
after the cap, with the same pool size.
Mechanism tested: completing the routing (all cavities on resonance) gives starts in the fully locked valley family
that BASE's random cap rarely samples. Judged at 1200 s with the valley gate.
"""
import numpy as np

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
    h = Z.shape[0]
    Z = np.clip(np.asarray(ctx.to_z(ctx.resonate(ctx.to_x(Z))), float), -14, 14)
    ctx.log("resfinal cap:", h, "resonance-completed starts, no originals")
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
        while pool.shape[0] > 256 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)
            k = max(256, pool.shape[0] // 2)
            o = top(z, best, z.shape[0])
            kt = k - k // 4
            rest = o[kt:]
            o = np.concatenate([o[:kt], ctx.rng.choice(rest, k - kt, replace=False)])
            pool = z[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)))
        ti = np.flatnonzero(tm)
        S = np.asarray(ctx.to_x(pool[:64]), float).copy()
        j = ctx.rng.choice(ti, S.shape[0])
        S[np.arange(S.shape[0]), j] = -S[np.arange(S.shape[0]), j]
        pool = np.concatenate([pool, np.clip(np.asarray(ctx.to_z(S), float), -14, 14)], 0)
        ctx.log("ressign: +", S.shape[0], "single-flip siblings of the top rows; pool", pool.shape[0])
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

"""R2 ffhead: ffrace's early full-fidelity descent, then BASE's low-fidelity race on the audition survivors.

Sibling of ffhand (same round-1 motivation: the ff frame is ~0.14 deeper at 300 s but ~0.05 shallower at 1200 s).
ffhand only lets the ff audition choose the starts; ffhead also keeps ffrace's early depth:
  1. ff audition of BASE's random 1024 starts (AUD_STEPS steps, tunings frozen) -> KEEP;
  2. full-fidelity descent of the best 64 (BASE's descent rule) until HEAD_FRAC of the global phase;
  3. the descended 64 plus the other KEEP-64 audition survivors enter BASE's low-fidelity race (50-step rungs to
     128, extra low-fi steps until the switch time), full-fidelity re-rank to 64, descent until the hand-over.
Basin-selection mechanism tested: whether an early committed descent (which gives 300-s depth) and a later low-fi
breadth race over the same survivors can coexist: do the descended rows keep their lead through the race, or does the
race move the hand-over into another (deeper) valley found by the undescended survivors? Judged at 300 and 1200 s.
"""
import numpy as np

AUD_STEPS, KEEP, CAP, FID, HEAD_FRAC = 6, 256, 1024, 10, 0.3


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.clip(np.asarray(ctx.transplant_all(), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > CAP:
        Z = Z[ctx.rng.choice(Z.shape[0], CAP, replace=False)]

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

    Z = pad(Z)
    z, best = race(Z, AUD_STEPS, 50, 0.1)
    pool = z[np.argsort(best)[:KEEP]]
    ctx.log("ff audition", Z.shape[0], "->", pool.shape[0], float(np.min(best)))

    head, rest = pool[:64], pool[64:]
    m = np.zeros_like(head); v = np.zeros_like(head)
    t0, t_end, s = ctx.elapsed(), HEAD_FRAC * ctx.budget, 0
    while ctx.elapsed() < t_end:
        s += 1
        f, g = ev(head, 50)
        lr = 0.12 * (1 - min((ctx.elapsed() - t0) / max(t_end - t0, 1.0), 1.0)) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        head = np.clip(head - step, -14, 14)
    pool = np.concatenate([head, rest], 0)
    ctx.log("ff head descent", s, "steps")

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

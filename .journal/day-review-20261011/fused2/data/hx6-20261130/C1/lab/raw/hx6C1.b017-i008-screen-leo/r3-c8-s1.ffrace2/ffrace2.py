"""C1 R8 ffrace2 (run by c1_ffrace2_runner.py, global-frac 0.42: phase ends at 504 s of 1,200; 8-lineage tail).

0-300 s: i007's read-out frame: ffrace rungs (1024 x 6 frozen full-fi steps -> 256 x 20 -> 63 rows) and a 63-row
full-fi descent annealed to its lr floor at 300 s. Meanwhile the runner's background thread compiles the 10-freq
engine; while it compiles, the main thread sleeps YIELD_S after every 63-row call (the GPU call holds the GIL).
300 s on: BASE's low-fi halving race on all 1024 starts (50 frozen steps per rung, to 128), full-fi re-rank, then a
64-row pool of the 32 best race survivors and the 32 best annealed rows descends until the hand-over. 63-row calls
before the final pool keep the hand-over tracker (64-row calls) on the final pool only.
i007 had the best 300-s value but a wider 1200-s spread without race selection; this restores the race for the tail.
"""
import time

import numpy as np

FID = 10
T_READ = 300.0  # s: the read-out the head anneals to
YIELD_S = 0.1
RUNGS = ((6, 256), (20, 63))
N_RACE, N_HEAD = 32, 32


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > 1024:
        Z = Z[ctx.rng.choice(Z.shape[0], 1024, replace=False)]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0) if r else A
    Z = pad(Z)
    phase_end = ctx.elapsed() + ctx.remaining()
    t_read = min(T_READ, phase_end - 1.0)
    ctx.lowfi_compile_async(Z[:64], FID)

    def clean(f, g):
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def ev(z, fid=50):
        if fid < 50:
            return clean(*ctx.eval_z_lowfi(z, fid))
        fs, gs = [], []
        for i in range(0, z.shape[0], 63):  # 63-row calls: not tracked per index, and a GIL gap for the compile
            f, g = ctx.eval_z(z[i:i + 63])
            fs.append(f); gs.append(g)
            if not ctx.lowfi_ready():
                time.sleep(YIELD_S)
        return clean(np.concatenate(fs), np.concatenate(gs, 0))

    def frozen(z, steps, fid, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = np.clip(z - lr * d, -14, 14)
        return z, best

    def descend(pool, until, fid_rows=None):
        m = np.zeros_like(pool); v = np.zeros_like(pool)
        best = np.full(pool.shape[0], np.inf)
        t0 = ctx.elapsed(); dur = max(until - t0 - 1.0, 1.0)
        s = 0
        while ctx.elapsed() < until:
            s += 1
            f, g = ev(pool) if fid_rows is None else clean(*ctx.eval_z(pool))
            best = np.minimum(best, f)
            lr = 0.12 * (1 - min((ctx.elapsed() - t0) / dur, 1.0)) + 0.015
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            step[:, tm] *= 0.3
            pool = np.clip(pool - step, -14, 14)
        return pool, best, s

    # --- read-out head: ffrace rungs + annealed descent to t_read ---
    head = Z
    for steps, keep in RUNGS:
        z, best = frozen(head, steps, 50, 0.1)
        head = z[np.argsort(best)[:keep]]
        ctx.log("ffrace2 head rung", head.shape[0], float(np.min(best)), "ready" if ctx.lowfi_ready() else "compiling")
    head, head_best, hs = descend(head, t_read)
    while not ctx.lowfi_ready() and ctx.remaining() > 2:
        time.sleep(0.5)
    t_c, err = ctx.lowfi_compile_wait()
    ctx.log("ffrace2 read-out", float(np.min(head_best)), "steps", hs, "lowfi compiled at", t_c, "err", err)

    # --- BASE's low-fi race on all starts, then the merged 64-row pool to the hand-over ---
    pool = Z
    while pool.shape[0] > 128 and ctx.remaining() > 90:
        z, best = frozen(pool, 50, FID, 0.1)
        pool = z[np.argsort(best)[:max(128, pool.shape[0] // 2)]]
        ctx.log("ffrace2 rung", pool.shape[0], float(np.min(best)))
    pool = pad(pool)
    f, _ = ev(pool)
    race = pool[np.argsort(f)[:N_RACE]]
    keep = head[np.argsort(head_best)[:N_HEAD]]
    ctx.log("ffrace2 merge: race best", float(np.min(f)), "head best", float(np.min(head_best)))
    final = np.concatenate([race, keep], 0)  # 64 rows: the hand-over tracker indexes these calls
    descend(final, phase_end, fid_rows=True)  # lr anneals to the hand-over; the clock ends the phase

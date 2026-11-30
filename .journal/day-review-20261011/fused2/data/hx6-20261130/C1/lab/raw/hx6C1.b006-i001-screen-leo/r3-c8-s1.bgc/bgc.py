"""C1 R1 bgc: hide the low-fidelity compile behind full-fidelity work, then BASE's race with an early switch.

BASE blocks ~100 s at the start compiling the 10-frequency engine (first lowfi call), with the GPU idle, and logs its
first full-fidelity value only at ~280 s of a 1,200-s run. Here a background thread (runner-provided) does that first lowfi call
(XLA compile is CPU work) while the main thread runs ffrace's full-fidelity head on all starts (1024 x 6 frozen steps
-> 256 x 20 -> 63 rows) and polishes those 63 until the compile ends. Then BASE's low-fi halving race on all 1024
starts (50 frozen steps per rung, 1024 -> 128), switching to full fidelity as soon as the halving reaches 128
(no extra low-fi steps). Final pool: 48 best race survivors (full-fi re-rank) + 16 best head rows, BASE's descent.
"""
import time

import numpy as np

FID = 10
HEAD_RUNGS = ((6, 256), (20, 63))  # full-fidelity (steps, survivors); 63 rows keep the head out of the 64-row tracker
N_RACE, N_HEAD = 48, 16
YIELD_S = 0.25  # sleep after each 63-row full-fi call while compiling: the GPU call starves the compile thread
HEAD_MAX = 0.31  # of the phase: after this the head stops and the main thread only waits for the compile
SWITCH_LATEST = 0.62  # of the phase: stop the race here even if it has not reached 128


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

    def clean(f, g):
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    def ev(z, fid):
        if fid < 50:
            return clean(*ctx.eval_z_lowfi(z, fid))
        if ctx.lowfi_ready():
            return clean(*ctx.eval_z(z))
        fs, gs = [], []
        for i in range(0, z.shape[0], 63):  # 63-row calls (not 64: the hand-over tracker indexes 64-row calls)
            f, g = ctx.eval_z(z[i:i + 63])
            fs.append(f); gs.append(g)
            if not ctx.lowfi_ready():
                time.sleep(YIELD_S)
        return clean(np.concatenate(fs), np.concatenate(gs, 0))

    # --- background compile of the low-fi engine (thread provided by the runner, c1_bgc_runner.py) ---
    ctx.lowfi_compile_async(Z[:64], FID)

    # --- full-fidelity head (ffrace) while compiling ---
    def frozen_race(z, steps, fid, lr):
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

    head = Z
    for steps, keep in HEAD_RUNGS:
        z, best = frozen_race(head, steps, 50, 0.1)
        o = np.argsort(best)[:keep]
        head, head_f = z[o], best[o]
        ctx.log("bgc head rung", head.shape[0], float(np.min(best)), "compiled" if ctx.lowfi_ready() else "compiling")
    hm = np.zeros_like(head); hv = np.zeros_like(head)
    hs = 0
    while not ctx.lowfi_ready() and ctx.elapsed() < HEAD_MAX * phase_end:
        hs += 1
        f, g = ev(head, 50)
        head_f = np.minimum(head_f, f)
        hm, hv, d = ctx.adam(hm, hv, g, hs)
        step = 0.1 * d
        step[:, tm] *= 0.3
        head = np.clip(head - step, -14, 14)
    while not ctx.lowfi_ready() and ctx.remaining() > 2:
        time.sleep(0.5)
    t_c, err = ctx.lowfi_compile_wait()
    ctx.log("bgc lowfi compiled at", t_c, "err", err, "head polish steps", hs,
            "head best", float(np.min(head_f)))

    # --- BASE's low-fi halving race on all starts, switch at 128 ---
    t_latest = SWITCH_LATEST * phase_end
    pool = Z
    while pool.shape[0] > 128 and ctx.elapsed() < t_latest:
        z, best = frozen_race(pool, 50, FID, 0.1)
        o = np.argsort(best)[:max(128, pool.shape[0] // 2)]
        pool = z[o]
        ctx.log("bgc rung", pool.shape[0], float(np.min(best)))
    pool = pad(pool)

    # --- full fidelity: re-rank race survivors, merge head rows, BASE's descent ---
    f, _ = ev(pool, 50)
    race_top = pool[np.argsort(f)[:N_RACE]]
    head_top = head[np.argsort(head_f)[:N_HEAD]]
    pool = np.concatenate([race_top, head_top], 0)
    ctx.log("bgc switch", float(np.min(f)), float(np.min(head_f)))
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

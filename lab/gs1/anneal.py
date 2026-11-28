"""GS1 arm anneal40: a physics-style global stage in place of steered-r14's racing (search(ctx), HX1 Context).

Same start set, budget split and hand-over as global40's racing (lab/ct1/global_phase.py runs it in the first 40 %):
  * start: every lib-v4 transplant outside the target's C4 orbit plus 256 resonant fresh starts, clipped, capped at
    1024 by a random subset and padded to a multiple of 64 exactly as steered-r14 does;
  * stage 1 (low-fi, until half the window after the 10-frequency engine compiles): annealed Langevin on the
    10-frequency grid, tunings frozen as in the racing; blocks of 50 steps at lr 0.1, each followed by the racing's
    halving cut (keep max(128, n/2) by the block's best) while more than 128 chains remain; then blocks of 40 at lr 0.06;
  * stage 2 (full fidelity, rest of the window): re-rank, keep 64, Langevin with the racing's lr 0.12 -> 0.015 and
    tuning steps x 0.3;
  * dynamics: z <- z - lr * Adam direction + sigma(t) * N(0, 1) on non-tuning coordinates, per-row Adam step counts;
    temperature T = sigma^2 cools geometrically from SIGMA0^2 to SIGMA0^2 * COOL over the window;
  * water cycle: every RESPAWN_S seconds the worst 16 chains (by running best) restart at the best 16 plus
    RESPAWN_NOISE * N(0, 1) on non-tuning coordinates, with Adam state reset (rep2-long's refresh).
SIGMA0 was calibrated on R3 c2 (not Round 4): the median RMS of the first ten low-fi Adam steps (lr 0.1, free
coordinates) of the start pool; see docs/research/2026-11-28-gs1-protocol.md, addendum. GS1_ANNEAL_CALIBRATE=1 runs
only that measurement (plain Adam, no noise) and logs it.
"""
import os

import numpy as np

SIGMA0 = 0.05  # R3 c2 calibration (job 65414690): median early Adam step RMS 0.0496
COOL = 1e-4  # T_end / T0 (sigma_end = 0.01 * SIGMA0)
RESPAWN_S, RESPAWN_K, RESPAWN_NOISE = 100.0, 16, 0.1
LR_RUNG, LR_LATE, RUNG, LATE = 0.1, 0.06, 50, 40


def search(ctx):
    calibrate = os.environ.get("GS1_ANNEAL_CALIBRATE") == "1"
    if SIGMA0 is None and not calibrate:
        raise RuntimeError("anneal40: SIGMA0 not calibrated")
    lb, ub = np.asarray(ctx.lb, float), np.asarray(ctx.ub, float)
    span, tm = ub - lb, np.asarray(ctx.tuning_mask, bool)
    free = ~tm
    rng = ctx.rng
    X = np.clip(np.asarray(ctx.transplant_all(), float), lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    if Z.shape[0] > 1024:
        Z = Z[rng.choice(Z.shape[0], 1024, replace=False)]

    def pad(A):
        r = (-A.shape[0]) % 64
        return np.concatenate([A, A[rng.integers(0, A.shape[0], r)]], 0) if r else A

    def ev(z, fid):
        f, g = ctx.eval_z(z) if fid >= 50 else ctx.eval_z_lowfi(z, fid)
        return (np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3),
                np.nan_to_num(np.asarray(g, float)))

    z = pad(Z)
    t0 = ctx.elapsed()
    ev(z[:64], 10)  # builds the low-fi engine, as the racing's first call
    window = max(ctx.remaining(), 1.0)
    t_switch = ctx.elapsed() + 0.5 * ctx.remaining()

    def sigma():
        f = min(max((ctx.elapsed() - t0) / window, 0.0), 1.0)
        return 0.0 if calibrate else SIGMA0 * np.sqrt(COOL ** f)

    st = dict(m=np.zeros_like(z), v=np.zeros_like(z), t=np.zeros(len(z)), best=np.full(len(z), np.inf),
              last=ctx.elapsed())
    cal = []

    def step(z, fid, lr, tune_scale):
        f, g = ev(z, fid)
        st["best"] = np.minimum(st["best"], f)
        if tune_scale == 0.0:
            g = g.copy()
            g[:, tm] = 0.0
        st["t"] += 1
        st["m"], st["v"], d = ctx.adam(st["m"], st["v"], g, st["t"][:, None])
        dz = lr * d
        dz[:, tm] *= tune_scale
        if calibrate and len(cal) < 10:
            cal.append(float(np.sqrt(np.mean(dz[:, free] ** 2))))
            if len(cal) == 10:
                ctx.log("anneal calibration rms_early_step", cal, "median", float(np.median(cal)))
        noise = np.zeros_like(z)
        noise[:, free] = sigma() * rng.standard_normal((len(z), int(free.sum())))
        z = np.clip(z - dz + noise, -14, 14)
        if ctx.elapsed() - st["last"] > RESPAWN_S and len(z) >= 2 * RESPAWN_K and not calibrate:
            st["last"] = ctx.elapsed()
            o = np.argsort(st["best"], kind="stable")
            top, bad = o[:RESPAWN_K], o[-RESPAWN_K:]
            z[bad] = z[top]
            z[np.ix_(bad, np.flatnonzero(free))] += RESPAWN_NOISE * rng.standard_normal((RESPAWN_K, int(free.sum())))
            for k in ("m", "v"):
                st[k][bad] = 0.0
            st["t"][bad], st["best"][bad] = 0.0, np.inf
        return z, f

    def keep(z, idx):
        for k in ("m", "v", "t", "best"):
            st[k] = st[k][idx]
        return z[idx]

    # stage 1: low fidelity, halving cuts at the racing's points
    while z.shape[0] > 128 and ctx.elapsed() < t_switch:
        blk = np.full(len(z), np.inf)
        for _ in range(RUNG):
            z, f = step(z, 10, LR_RUNG, 0.0)
            blk = np.minimum(blk, f)
            if ctx.remaining() < 2:
                break
        k = max(128, z.shape[0] // 2)
        z = keep(z, np.argsort(blk, kind="stable")[:k])
        ctx.log("anneal rung", z.shape[0], float(blk.min()), "sigma", round(sigma(), 4))
    while ctx.elapsed() < t_switch - 15 and z.shape[0] >= 64:
        for _ in range(LATE):
            z, _ = step(z, 10, LR_LATE, 0.0)
            if ctx.remaining() < 2:
                break
    # stage 2: full fidelity on 64
    idx = np.concatenate([np.arange(len(z)), rng.integers(0, len(z), (-len(z)) % 64)]).astype(int)
    z = keep(z, idx)
    f, _ = ev(z, 50)
    z = keep(z, np.argsort(f, kind="stable")[:64])
    st["best"] = f[np.argsort(f, kind="stable")[:64]]
    ctx.log("anneal full-fidelity start", float(st["best"].min()), "sigma", round(sigma(), 4))
    tstart, dur = ctx.elapsed(), max(ctx.remaining(), 1.0)
    while True:
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        z, _ = step(z, 50, 0.12 * (1 - frac) + 0.015, 0.3)

"""HX6 B1 timing probe for i001 (smoke only, <= 300 s): compile time and throughput of the 5-point low-fi engine,
then the 10-point engine, against full fidelity. Logs only; keeps a full-fidelity value so the run is scored."""
import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    Z = Z[ctx.rng.choice(Z.shape[0], min(1024, Z.shape[0]), replace=False)]
    ctx.log("probe start", Z.shape)
    t = ctx.elapsed(); ctx.eval_z(Z[:64]); ctx.log("probe full first64", round(ctx.elapsed() - t, 2))
    t = ctx.elapsed()
    for _ in range(3):
        ctx.eval_z(Z[:64])
    ctx.log("probe full rate rows/s", round(192 / (ctx.elapsed() - t), 1))
    for nf in (5, 10):
        t = ctx.elapsed(); ctx.eval_z_lowfi(Z[:64], nf); ctx.log("probe build", nf, round(ctx.elapsed() - t, 2))
        t = ctx.elapsed(); ctx.eval_z_lowfi(Z[:512], nf)
        ctx.log("probe lowfi rate rows/s", nf, round(512 / (ctx.elapsed() - t), 1))
    m = np.zeros((64, Z.shape[1])); v = np.zeros_like(m); z = Z[:64].copy(); s = 0
    while True:
        s += 1
        f, g = ctx.eval_z(z)
        m, v, d = ctx.adam(m, v, g, s)
        z = np.clip(z - 0.1 * d, -14, 14)

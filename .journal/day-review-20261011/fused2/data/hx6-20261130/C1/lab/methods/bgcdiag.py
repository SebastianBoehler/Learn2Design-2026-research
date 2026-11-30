"""C1 diagnostic for bgc: background low-fi compile with the main thread idle (sleep-poll), to time the compile
without GPU/host contention; afterwards a plain full-fidelity descent on 64 transplants so the run has a value."""
import time

import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    X = np.clip(np.asarray(ctx.transplant_all(), float), lb + 1e-6 * (ub - lb), ub - 1e-6 * (ub - lb))
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))
    Z = Z[ctx.rng.choice(Z.shape[0], 64, replace=False)]
    t0 = ctx.elapsed()
    ctx.lowfi_compile_async(Z, 10)
    while not ctx.lowfi_ready() and ctx.remaining() > 3:
        time.sleep(1.0)
    ctx.log("bgcdiag idle compile: start", t0, "ready", ctx.lowfi_ready(), "wait result", ctx.lowfi_compile_wait()
            if ctx.lowfi_ready() else None)
    m = np.zeros_like(Z); v = np.zeros_like(Z)
    s = 0
    while True:
        s += 1
        f, g = ctx.eval_z(Z)
        m, v, d = ctx.adam(m, v, np.nan_to_num(g), s)
        Z = np.clip(Z - 0.1 * d, -14, 14)

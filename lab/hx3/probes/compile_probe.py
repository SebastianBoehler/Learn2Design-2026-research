"""HX3 check B candidate: one full evaluation of 64 transplants (engine build + compile), one 10-frequency low-fi
evaluation (second engine), then three more full calls for a warm rate; returns. The evaluator records first_eval_s,
first_lowfi_s, lowfi_build_s and the cache state."""
import numpy as np


def search(ctx):
    X = ctx.transplant_all()[:64]
    z = ctx.to_z(ctx.resonate(X))
    ctx.eval_z(z)
    ctx.log("full first", round(ctx.elapsed(), 1))
    ctx.eval_z_lowfi(z, 10)
    ctx.log("lowfi10 first", round(ctx.elapsed(), 1))
    t = ctx.elapsed()
    for _ in range(3):
        ctx.eval_z(z + 0.01 * ctx.rng.standard_normal(z.shape))
    ctx.log("full x3", round(ctx.elapsed() - t, 2), "s", np.isfinite(ctx.best()[0]))

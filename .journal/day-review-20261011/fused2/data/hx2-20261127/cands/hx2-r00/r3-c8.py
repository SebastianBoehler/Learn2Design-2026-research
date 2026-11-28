"""HX1 control: HV1's `lib` arm in the candidate interface (every lib-v4 transplant outside the target's orbit,
successive-halving audition Adam: 100/300/1000 steps keeping a quarter, then the best 16 in 500-step blocks)."""
import numpy as np

RUNGS, KEEP, FINAL_K, BLOCK = (100, 300, 1000), 0.25, 16, 500


def rung(ctx, z, steps):
    z = np.array(z, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    for s in range(1, steps + 1):
        merits, grads = ctx.eval_z(z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        m, v, d = ctx.adam(m, v, grads, s)
        z = z - ctx.lr(s, steps) * d
    return best, best_z


def halving(ctx, X):
    z = ctx.to_z(X)
    for steps in RUNGS:
        best, z = rung(ctx, z, steps)
        order = np.argsort(best, kind="stable")
        z = z[order[:max(FINAL_K, int(np.ceil(len(z) * KEEP)))]]
    z = z[:FINAL_K]
    while True:
        best, z = rung(ctx, z, BLOCK)


def search(ctx):
    halving(ctx, ctx.transplant_all())

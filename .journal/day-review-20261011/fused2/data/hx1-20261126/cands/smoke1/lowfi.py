"""HX1 smoke: low-fidelity grids vs the full 50-frequency merit on 64 library transplants, then plain Adam."""
import numpy as np


def search(ctx):
    X = ctx.transplant_all()[:64]
    z = ctx.to_z(ctx.resonate(X))
    full, _ = ctx.eval_z(z)
    for nf in (5, 10, 25):
        t = ctx.elapsed()
        lo, _ = ctx.eval_z_lowfi(z, nf)
        ok = (full < 900) & (lo < 900)
        c = np.corrcoef(full[ok], lo[ok])[0, 1] if ok.sum() > 2 else float("nan")
        ctx.log(f"nfreq {nf}: build+eval {ctx.elapsed() - t:.0f}s, feasible both {ok.sum()}/64, corr {c:.3f}, "
                f"mean diff {np.mean(lo[ok] - full[ok]) if ok.any() else float('nan'):.3f}")
    m, v = np.zeros_like(z), np.zeros_like(z)
    s = 0
    while True:
        s += 1
        merits, g = ctx.eval_z(z)
        m, v, d = ctx.adam(m, v, g, s)
        z = z - ctx.lr(min(s, 2000), 2000) * d

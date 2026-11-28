import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    ntm = ~tm
    B = 64

    def tz(X):
        X = np.array(X, float)
        lo = lb + 1e-3 * span
        hi = ub - 1e-3 * span
        X[:, ntm] = np.clip(X[:, ntm], lo[ntm], hi[ntm])
        Z = np.asarray(ctx.to_z(X), float)
        return np.clip(np.nan_to_num(Z, nan=0.0, posinf=30.0, neginf=-30.0), -30, 30)

    def ev(Z):
        n = len(Z)
        pad = (-n) % B
        if pad:
            Z = np.concatenate([Z, np.repeat(Z[:1], pad, 0)], 0)
        fs, gs = [], []
        for i in range(0, len(Z), B):
            f, g = ctx.eval_z(Z[i:i + B])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.concatenate(fs)[:n]
        g = np.concatenate(gs)[:n]
        return np.nan_to_num(f, nan=1e9, posinf=1e9), np.nan_to_num(g)

    def adam_run(Z, steps, tune_fac, cycles=1):
        """Adam with per-dim lr scale; tune_fac=0 freezes tunings. Keeps row-best."""
        Z = Z.copy()
        scale = np.ones(Z.shape[1])
        scale[tm] = tune_fac
        bestZ = Z.copy()
        bestF = np.full(len(Z), np.inf)
        per = max(1, steps // cycles)
        for c in range(cycles):
            m = np.zeros_like(Z)
            v = np.zeros_like(Z)
            for s in range(1, per + 1):
                f, g = ev(Z)
                imp = f < bestF
                bestF[imp] = f[imp]
                bestZ[imp] = Z[imp]
                m, v, d = ctx.adam(m, v, g, s)
                Z = Z - ctx.lr(s, per) * d * scale
            # restore row-best at cycle boundary
            Z = bestZ.copy()
        f, _ = ev(Z)
        imp = f < bestF
        bestF[imp] = f[imp]
        bestZ[imp] = Z[imp]
        return bestZ, bestF

    # ---- 1. screen all transplants, raw and resonance-snapped
    X0 = np.asarray(ctx.transplant_all(), float)
    Xr = np.asarray(ctx.resonate(X0), float)
    Za, Zb = tz(X0), tz(Xr)
    fa, _ = ev(Za)
    fb, _ = ev(Zb)
    use_b = fb < fa
    Z = np.where(use_b[:, None], Zb, Za)
    f = np.where(use_b, fb, fa)
    ctx.log("screen best", float(f.min()), "n", len(f))

    # dedupe near-identical merits, take top 256
    order = np.argsort(f)
    keep, seen = [], []
    for i in order:
        if all(abs(f[i] - s) > 1e-6 for s in seen):
            keep.append(i)
            seen.append(f[i])
        if len(keep) >= 256:
            break
    Z = Z[keep]

    # ---- 2. successive halving, tunings frozen (lock preserved)
    Z, f = adam_run(Z, 100, 0.0)
    top = np.argsort(f)[:128] if len(f) > 128 else np.arange(len(f))
    Z, f = adam_run(Z[top], 150, 0.0)
    top = np.argsort(f)[:64]
    Z, f = adam_run(Z[top], 250, 0.0)
    ctx.log("frozen phase best", float(f.min()))

    # ---- 3. release tunings with tiny steps, cyclic restarts until budget ends
    while True:
        Z, f = adam_run(Z, 400, 0.003, cycles=2)
        ctx.log("release best", float(f.min()))
        # refresh with a frozen-tuning polish, which also keeps non-tuning params tuned
        Z, f = adam_run(Z, 100, 0.0)

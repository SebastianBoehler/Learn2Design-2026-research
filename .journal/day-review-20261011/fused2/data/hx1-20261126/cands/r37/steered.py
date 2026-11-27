import numpy as np

def search(ctx):
    n = ctx.dim
    X0 = np.asarray(ctx.transplant_all(), dtype=float)
    X0 = np.clip(X0, ctx.lb, ctx.ub)
    tm = np.asarray(ctx.tuning_mask, dtype=bool)
    free = (~tm).astype(float)
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)

    def pad(Z):
        k = Z.shape[0]
        r = (-k) % 64
        if r:
            Z = np.concatenate([Z, np.repeat(Z[-1:], r, axis=0)], 0)
        return Z, k

    def clean(f):
        f = np.asarray(f, float).copy()
        f[~np.isfinite(f)] = 1e9
        return f

    # one-shot full-fidelity merit ranking of all transplants
    Z0 = np.asarray(ctx.to_z(X0), float)
    merits = []
    for i in range(0, Z0.shape[0], 64):
        blk, k = pad(Z0[i:i + 64])
        f, _ = ctx.eval_z(blk)
        merits.append(clean(f)[:k])
    merits = np.concatenate(merits)
    order = np.argsort(merits)
    R = 192
    sel = order[:R]
    z = Z0[sel].copy()
    ctx.log("screened", len(merits), "best", float(merits[order[0]]))

    T = 600
    best_row = z.copy()
    best_val = merits[sel].copy()
    while True:
        m = np.zeros_like(z); v = np.zeros_like(z)
        for s in range(1, T + 1):
            f, g = ctx.eval_z(z)
            f = clean(f)
            g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
            imp = f < best_val
            best_val = np.where(imp, f, best_val)
            best_row[imp] = z[imp]
            g = g * free
            frac = s / T
            if frac > 0.4 and frac < 0.9:
                lam = 0.05 * (frac - 0.4) / 0.5
                u = 1.0 / (1.0 + np.exp(-z))
                tgt = (u > 0.5).astype(float)
                gn = np.linalg.norm(g, axis=1, keepdims=True) + 1e-12
                pull = 2.0 * (u - tgt) * u * (1.0 - u)
                pn = np.linalg.norm(pull * free, axis=1, keepdims=True) + 1e-12
                g = g + lam * gn / pn * pull * free
            m, v, d = ctx.adam(m, v, g, s)
            z = z - ctx.lr(s, T) * np.asarray(d) * free
            z = np.clip(z, -12.0, 12.0)
        # warm restart: rows restart from their best iterate; worst rows copy best rows
        idx = np.argsort(best_val)
        z = best_row.copy()
        half = R // 2
        worst = idx[half:]
        good = idx[:half]
        z[worst] = best_row[good]
        # small free-parameter jitter on the copies to diversify
        z[worst] += 0.15 * ctx.rng.standard_normal(z[worst].shape) * free
        best_val[worst] = best_val[good]
        best_row[worst] = best_row[good]

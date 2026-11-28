import numpy as np


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    tmask = np.asarray(ctx.tuning_mask, dtype=bool)
    free = (~tmask).astype(float)
    rng = ctx.rng

    def clean(f, g):
        f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e6, posinf=1e6, neginf=1e6)
        g = np.nan_to_num(np.asarray(g, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    X = np.asarray(ctx.transplant_all(), dtype=float)
    X = np.clip(X, lb, ub)
    n0 = X.shape[0]
    pad = (-n0) % 64
    if pad:
        X = np.concatenate([X, X[rng.integers(0, n0, pad)]], axis=0)
    Z = np.clip(np.asarray(ctx.to_z(X), dtype=float), -12, 12)

    # screen the whole library at full fidelity
    fs = []
    for i in range(0, Z.shape[0], 64):
        f, g = ctx.eval_z(Z[i:i + 64])
        fs.append(np.nan_to_num(np.asarray(f, dtype=float), nan=1e6))
    fs = np.concatenate(fs)
    order = np.argsort(fs)
    npop = 256
    if Z.shape[0] < npop:
        reps = int(np.ceil(npop / Z.shape[0]))
        idx = np.tile(order, reps)[:npop]
    else:
        idx = order[:npop]
    z = Z[idx].copy()
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    smooth = fs[idx].copy()

    t0 = ctx.elapsed()
    total = float(ctx.budget)
    span = max(total - t0 - 25.0, 30.0)
    s = 0
    sigma0 = 0.06
    while True:
        s += 1
        prog = min(max((ctx.elapsed() - t0) / span, 0.0), 1.0)
        # staged culling
        target = 256 if prog < 0.25 else (128 if prog < 0.5 else 64)
        if z.shape[0] > target:
            keep = np.argsort(smooth)[:target]
            z, m, v, smooth = z[keep], m[keep], v[keep], smooth[keep]
        f, g = ctx.eval_z(z)
        f, g = clean(f, g)
        smooth = 0.7 * smooth + 0.3 * f if s > 1 else f
        m, v, d = ctx.adam(m, v, g, s)
        d = np.nan_to_num(np.asarray(d, dtype=float))
        lr = 0.2 - 0.17 * prog
        temp = (1.0 - prog) ** 2
        if prog < 0.75:
            mult = free
            noise_mask = free
        else:
            mult = free + 0.2 * (1 - free)
            noise_mask = free * 0.0
        noise = rng.standard_normal(z.shape) * (sigma0 * np.sqrt(temp)) * noise_mask
        # infeasible chains get extra push from gradient only (no extra noise)
        infeas = (f >= 1000.0)[:, None]
        noise = np.where(infeas, 0.3 * noise, noise)
        z = z - lr * d * mult + noise
        z = np.clip(z, -12, 12)

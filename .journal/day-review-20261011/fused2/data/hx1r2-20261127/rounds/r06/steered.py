import numpy as np


def search(ctx):
    rng = ctx.rng
    tm = np.asarray(ctx.tuning_mask).astype(bool)
    ntm = ~tm

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())), dtype=float)
    n0 = X0.shape[0]

    def pad64(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[:r] if A.shape[0] >= r else np.repeat(A[:1], r, 0)], 0)
        return A

    # ---- phase A: score all resonant transplants
    merits = np.empty(n0)
    for i in range(0, n0, 256):
        blk = X0[i:i + 256]
        nb = blk.shape[0]
        f, _ = ctx.eval_x(pad64(blk))
        merits[i:i + nb] = np.asarray(f)[:nb]
    order = np.argsort(merits)
    P = 256
    sel = order[:P]
    if len(sel) < P:
        sel = np.concatenate([sel, rng.choice(sel, P - len(sel))])
    X = X0[sel].copy()
    T0 = X[:, tm].copy()
    z = np.nan_to_num(np.asarray(ctx.to_z(X), dtype=float), nan=0.0, posinf=12.0, neginf=-12.0)
    z[:, tm] = 0.0
    z = np.clip(z, -14, 14)
    m = np.zeros_like(z)
    v = np.zeros_like(z)

    t_start = ctx.elapsed()
    t_end = t_start + ctx.remaining() - 12.0
    span = max(t_end - t_start, 1.0)

    s = 0
    last_pop = 256
    while True:
        frac = min(max((ctx.elapsed() - t_start) / span, 0.0), 1.0)
        # population schedule
        target = 256 if frac < 0.15 else (128 if frac < 0.5 else 64)

        x = np.array(ctx.to_x(z), dtype=float)
        x[:, tm] = T0
        f, g = ctx.eval_x(x)
        f = np.asarray(f, dtype=float)
        g = np.nan_to_num(np.asarray(g, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
        g[:, tm] = 0.0
        s += 1

        if z.shape[0] > target:
            idx = np.argsort(f)[:target]
            z, m, v, T0, g, f = z[idx], m[idx], v[idx], T0[idx], g[idx], f[idx]
        elif s % 25 == 0 and frac < 0.85:
            # population-annealing resample (systematic)
            fc = np.minimum(f, 50.0)
            beta = 5.0 + 60.0 * frac
            w = np.exp(-beta * (fc - fc.min()))
            w /= w.sum()
            n = len(w)
            u = (rng.random() + np.arange(n)) / n
            idx = np.minimum(np.searchsorted(np.cumsum(w), u), n - 1)
            z, m, v, T0, g = z[idx], m[idx], v[idx], T0[idx], g[idx]

        m, v, d = ctx.adam(m, v, g, s)
        lr = 0.15 * (1.0 - frac) + 0.015
        z = z - lr * np.asarray(d)
        if frac < 0.8:
            sig = 0.10 * (1.0 - frac / 0.8) ** 2
            z = z + sig * rng.standard_normal(z.shape) * ntm
        z[:, tm] = 0.0
        z = np.clip(z, -14, 14)

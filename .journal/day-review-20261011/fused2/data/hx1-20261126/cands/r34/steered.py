import numpy as np

def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask).astype(bool)
    free = ~tm
    X0 = np.asarray(ctx.transplant_all())
    Z0 = np.asarray(ctx.to_z(X0))
    Z0 = np.clip(Z0, -10, 10)
    n0 = len(Z0)

    def ev(Z):
        f, g = ctx.eval_z(Z)
        f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e6, posinf=1e6, neginf=1e6)
        g = np.nan_to_num(np.asarray(g, dtype=float))
        return f, g

    # initial full-fidelity scoring of every transplant
    f0 = np.empty(n0)
    CH = 256
    for i in range(0, n0, CH):
        blk = Z0[i:i + CH]
        k = len(blk)
        pad = (-k) % 64
        if pad:
            blk = np.vstack([blk, blk[:pad]])
        f, _ = ev(blk)
        f0[i:i + k] = f[:k]

    N = 256
    order = np.argsort(f0)
    n_top = min(192, n0)
    idx = list(order[:n_top])
    rest = order[n_top:]
    if len(rest) > 0 and N - n_top > 0:
        idx += list(rng.choice(rest, size=min(N - n_top, len(rest)), replace=False))
    while len(idx) < N:
        idx.append(int(order[rng.integers(0, min(n0, 64))]))
    Z = Z0[np.array(idx[:N])].copy()

    delta = np.full((N, dim), 0.3)
    gprev = np.zeros((N, dim))
    fcur = np.full(N, 1e6)
    step = 0
    D_MAX, D_MIN = 2.0, 1e-3
    while True:
        step += 1
        f, g = ev(Z)
        fcur = f
        g = g * free[None, :]
        s = g * gprev
        grow = s > 0
        shrink = s < 0
        delta = np.where(grow, np.minimum(delta * 1.2, D_MAX), delta)
        delta = np.where(shrink, np.maximum(delta * 0.5, D_MIN), delta)
        g = np.where(shrink, 0.0, g)
        Z = Z - np.sign(g) * delta * free[None, :]
        Z = np.clip(Z, -10, 10)
        gprev = g

        if step % 40 == 0:
            order = np.argsort(fcur)
            top = order[:32]
            worst = order[-64:]
            for r in worst:
                a, b = rng.choice(top, size=2, replace=False)
                mask = rng.random(dim) < 0.5
                child = np.where(mask, Z[a], Z[b])
                child[tm] = Z[a][tm]
                child[free] += rng.normal(0, 0.3, size=int(free.sum()))
                Z[r] = np.clip(child, -10, 10)
                delta[r] = 0.3
                gprev[r] = 0.0

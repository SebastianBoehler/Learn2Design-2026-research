import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    T0, total = S.T0, S.total
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is None:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)
        B.descend(pool, until=0.38, max_steps=60)
        B.cut(pool, 64)
        return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low, use_low=False)

    # pay the full-fidelity compile early (small batch), so later full evals are fast
    try:
        ctx.eval_z(np.array(pool.z[:64], float))
    except Exception:
        pass

    B.race(pool, until=0.30, nfreq=10, rung_steps=50, keep=0.5,
           floor=128, lr=0.1, tuning_scale=0.0)
    B.descend(pool, until=0.35, nfreq=10)
    if pool.z.shape[0] > 128:
        B.cut(pool, 128)

    z = np.array(pool.z, float)
    m = np.array(pool.m, float)
    v = np.array(pool.v, float)
    s = int(pool.t)
    low = np.array(pool.low, float)
    n = z.shape[0]
    r = (-n) % 64
    if r:
        idx = np.arange(n + r) % n
        z, m, v, low = z[idx], m[idx], v[idx], low[idx]
        n = z.shape[0]

    tidx = np.where(S.tm)[0]
    rng = S.rng

    def ev(Z):
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z_lowfi(Z[i:i + 64], 10)
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.concatenate(gs))
        return f, g

    def mutate(Z):
        X = np.asarray(ctx.to_x(Z), float).copy()
        if len(tidx) == 0:
            return Z.copy()
        for i in range(X.shape[0]):
            k = int(rng.integers(1, 5))
            js = rng.choice(tidx, size=min(k, len(tidx)), replace=False)
            for j in js:
                sg = 180.0 if rng.random() < 0.5 else -180.0
                if not (S.lo[j] <= X[i, j] + sg <= S.hi[j]):
                    sg = -sg
                X[i, j] = np.clip(X[i, j] + sg, S.lo[j], S.hi[j])
        return np.clip(np.nan_to_num(np.asarray(ctx.to_z(X), float)), -14, 14)

    end = T0 + 0.52 * total
    reserve = 20.0
    round_time = 4.0
    while ctx.elapsed() + 1.3 * round_time + reserve < end:
        t0 = ctx.elapsed()
        # mutants from the better half only
        order = np.argsort(low, kind="stable")
        half = order[: n // 2]
        src = half[np.arange(n) % len(half)]
        zb = mutate(z[src])
        Z = np.concatenate([z, zb], 0)
        M = np.concatenate([m, m[src]], 0)
        V = np.concatenate([v, v[src]], 0)
        L = np.concatenate([low, np.full(n, 1e9)], 0)
        for _ in range(4):
            s += 1
            f, g = ev(Z)
            L = np.minimum(L, f)
            M, V, dr = ctx.adam(M, V, g, s)
            Z = np.clip(Z - S.lr_now() * np.asarray(dr), -14, 14)
        # mutant i replaces row src[i]'s slot i only if it beat its own parent row i? use src parent for fairness
        parent_L = L[src]
        better = L[n:] < parent_L
        # replace the row slots; mutants that win overwrite their slot, others keep the slot's own parent
        slot_L = L[:n]
        take = better & (L[n:] < slot_L)
        z = np.where(take[:, None], Z[n:], Z[:n])
        m = np.where(take[:, None], M[n:], M[:n])
        v = np.where(take[:, None], V[n:], V[:n])
        low = np.minimum(L[:n], np.where(take, L[n:], 1e9))
        round_time = max(0.5 * round_time, ctx.elapsed() - t0)

    f, _ = ctx.eval_z(z)
    f = np.where(np.isfinite(f), f, 1e9)
    o = np.argsort(f, kind="stable")[:64]
    return dict(z=z[o], m=m[o], v=v[o], s=s, bestlow=np.minimum(low[o], f[o]), use_low=True)

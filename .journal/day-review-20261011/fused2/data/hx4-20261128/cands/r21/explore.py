import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768
    tm = np.asarray(S.tm, bool)
    tcols = np.where(tm)[0]
    rng = S.rng

    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        pass

    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=160, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    # phase 2: annealed, noisy unfreeze
    t_start = B.frac()
    t_end = 0.36
    span = max(t_end - t_start, 1e-3)
    while B.frac() < t_end:
        p = min(1.0, max(0.0, (B.frac() - t_start) / span))
        ts = 0.3 + 0.7 * p
        try:
            B.step(pool, nfreq=nf if nf is not None else 10, tuning_scale=ts)
        except Exception:
            break
        sigma = 0.15 * (1.0 - p)
        if sigma > 1e-3 and len(tcols) > 0:
            Z = np.asarray(pool.z)
            low = np.asarray(pool.low, float)
            order = np.argsort(np.where(np.isfinite(low), low, 1e9), kind="stable")
            rows = order[16:]
            if len(rows) > 0:
                noise = sigma * rng.standard_normal((len(rows), len(tcols)))
                Z[np.ix_(rows, tcols)] += noise
                Z = np.clip(Z, -14, 14)
                try:
                    pool.z = Z
                except Exception:
                    pass

    # phase 3: full-fidelity rerank, lock-parity niche pick
    ok = False
    try:
        B.rerank_full(pool, keep=160)
        ok = True
    except Exception:
        ok = False

    n = pool.z.shape[0]
    if ok and n > 64 and len(tcols) > 0:
        try:
            key = np.asarray(pool.full, float)
            key = np.where(np.isfinite(key), key, 1e9)
            order = np.argsort(key, kind="stable")
            Z = np.asarray(pool.z, float)
            X = np.asarray(ctx.to_x(Z), float)
            par = (np.round(X[:, tcols] / 180.0).astype(int) % 2).astype(np.int8)
            D = (par[:, None, :] != par[None, :, :]).sum(-1)
            near = max(2, int(0.03 * len(tcols)))
            n_protect = 32
            chosen, skipped = [], []
            for i in order:
                if len(chosen) >= 64:
                    break
                if len(chosen) < n_protect:
                    chosen.append(i)
                    continue
                close = int(np.sum(D[i, chosen] <= near))
                if close >= 2:
                    skipped.append(i)
                else:
                    chosen.append(i)
            for i in skipped:
                if len(chosen) >= 64:
                    break
                chosen.append(i)
            idx = np.array(chosen[:64])
            return dict(z=Z[idx], m=np.asarray(pool.m)[idx],
                        v=np.asarray(pool.v)[idx], s=pool.t,
                        bestlow=np.asarray(pool.low)[idx],
                        use_low=nf is not None)
        except Exception:
            pass

    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

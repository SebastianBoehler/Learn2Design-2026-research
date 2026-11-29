import numpy as np


def _full(B, pool):
    n = pool.z.shape[0]
    f, _ = B.evaluate(pool)
    f = np.asarray(f, float)[:n]
    return np.where(np.isfinite(f), f, 1e9)


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768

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
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.24, max_steps=30)
        B.cut(pool, 192)

    # unfreeze, first snapshot
    B.descend(pool, until=0.31, nfreq=nf)
    f1 = None
    if B.frac() < 0.35:
        try:
            f1 = _full(B, pool)
        except Exception:
            f1 = None

    # continue descent, second snapshot
    B.descend(pool, until=0.37, nfreq=nf)
    f2 = None
    if B.frac() < 0.45:
        try:
            f2 = _full(B, pool)
        except Exception:
            f2 = None

    n = pool.z.shape[0]
    if f2 is not None and n > 64:
        try:
            if f1 is not None and f1.shape == f2.shape:
                ok = (f1 < 100) & (f2 < 100)
                slope = np.where(ok, np.clip(f2 - f1, -0.5, 0.0), 0.0)
                score = f2 + 0.5 * slope
            else:
                score = f2.copy()
            order = np.argsort(score, kind="stable")
            prot = [int(i) for i in np.argsort(f2, kind="stable")[:16]]
            Z = np.asarray(pool.z, float)
            diff = Z[:, None, :] - Z[None, :, :]
            D = np.sqrt((diff ** 2).sum(-1))
            iu = np.triu_indices(n, 1)
            thr = 0.1 * float(np.median(D[iu]))
            chosen = list(prot)
            skipped = []
            for i in order:
                i = int(i)
                if len(chosen) >= 64:
                    break
                if i in chosen:
                    continue
                if D[i, chosen].min() < thr:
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

import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768

    pool = B.pool(B.starts(n_fresh=n_fresh))

    # compile the 10-frequency engine and the full-fidelity engine up front
    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None
    t_full = ctx.elapsed()
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        pass
    t_full = ctx.elapsed() - t_full

    # phase 1: 10-frequency successive halving, tunings frozen
    if nf is not None:
        B.race(pool, until=0.30, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend the survivors; leave room for the rerank
    until2 = 0.37
    # rerank of 192 rows is 3 full batches; keep a safety margin against the 0.75 deadline
    if ctx.budget > 0:
        until2 = min(until2, 0.70 - 6.0 * max(t_full, 1.0) / ctx.budget)
        until2 = max(until2, 0.31)
    B.descend(pool, until=until2, nfreq=nf)

    # phase 3: full-fidelity scoring of all survivors, duplicate-rejecting pick of 64
    ok = False
    try:
        B.rerank_full(pool, keep=192)
        ok = True
    except Exception:
        ok = False

    n = pool.z.shape[0]
    if ok and n > 64:
        try:
            key = np.asarray(pool.full, float)
            key = np.where(np.isfinite(key), key, 1e9)
            order = np.argsort(key, kind="stable")
            Z = np.asarray(pool.z, float)
            diff = Z[:, None, :] - Z[None, :, :]
            D = np.sqrt((diff ** 2).sum(-1))
            iu = np.triu_indices(n, 1)
            thr = 0.1 * float(np.median(D[iu]))
            chosen = [int(i) for i in order[:12]]
            skipped = []
            for i in order[12:]:
                if len(chosen) >= 64:
                    break
                if D[i, chosen].min() < thr:
                    skipped.append(int(i))
                else:
                    chosen.append(int(i))
            for i in skipped:
                if len(chosen) >= 64:
                    break
                chosen.append(i)
            idx = np.array(chosen[:64])
            return dict(z=np.asarray(pool.z)[idx], m=np.asarray(pool.m)[idx],
                        v=np.asarray(pool.v)[idx], s=pool.t,
                        bestlow=np.asarray(pool.low)[idx],
                        use_low=nf is not None)
        except Exception:
            pass

    if pool.z.shape[0] > 64:
        B.cut(pool, 64)

    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low,
                use_low=nf is not None)

import numpy as np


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

    # phase 1: 10-frequency successive halving, tunings frozen
    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=128, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    # phase 2: unfreeze tunings, descend the survivors
    B.descend(pool, until=0.34, nfreq=nf)

    # phase 3: full-fidelity rerank, short full-fidelity polish, rerank again
    ok = False
    try:
        B.rerank_full(pool, keep=128)
        ok = True
    except Exception:
        ok = False

    if ok:
        try:
            t_stop = S.T0 + 0.38 * S.total
            for _ in range(10):
                if ctx.elapsed() > t_stop:
                    break
                B.step(pool, nfreq=None)
            B.rerank_full(pool, keep=128)
        except Exception:
            pass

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
            chosen, skipped = [], []
            for i in order:
                if len(chosen) >= 64:
                    break
                if chosen and D[i, chosen].min() < thr:
                    skipped.append(i)
                else:
                    chosen.append(i)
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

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

    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.24, max_steps=30)
        B.cut(pool, 192)

    B.descend(pool, until=0.33, nfreq=nf)

    ok = False
    try:
        B.rerank_full(pool, keep=192)
        ok = True
    except Exception:
        ok = False

    def frac():
        return (ctx.elapsed() - S.T0) / S.total

    Z = np.asarray(pool.z, float).copy()
    M = np.asarray(pool.m, float).copy()
    V = np.asarray(pool.v, float).copy()
    L = np.asarray(pool.low, float).copy()
    F = np.asarray(pool.full, float).copy()
    F = np.where(np.isfinite(F), F, 1e9)
    st = int(pool.t)
    n = Z.shape[0]
    tm = np.asarray(S.tm, bool)
    rng = S.rng

    if ok and nf is not None and n >= 128:
        t_round = None
        while True:
            t_start = ctx.elapsed()
            if frac() > 0.46:
                break
            if t_round is not None and frac() + t_round / S.total > 0.50:
                break
            try:
                order = np.argsort(F, kind="stable")
                par = np.concatenate([order[:64], order[:64]])
                sig = rng.choice([0.03, 0.08, 0.15], size=(128, 1))
                noise = rng.standard_normal((128, Z.shape[1]))
                noise[:, tm] *= 0.3
                Zc = np.clip(Z[par] + sig * noise, -14, 14)
                Mc, Vc = M[par].copy(), V[par].copy()
                sc = st
                for _ in range(6):
                    sc += 1
                    fs, gs = [], []
                    for i in range(0, 128, 64):
                        f, g = ctx.eval_z_lowfi(Zc[i:i + 64], 10)
                        fs.append(np.asarray(f))
                        gs.append(np.asarray(g))
                    g = np.nan_to_num(np.concatenate(gs))
                    Mc, Vc, dr = ctx.adam(Mc, Vc, g, sc)
                    Zc = np.clip(Zc - S.lr_now() * np.asarray(dr), -14, 14)
                lows, fulls = [], []
                for i in range(0, 128, 64):
                    f, _ = ctx.eval_z(Zc[i:i + 64])
                    fulls.append(np.asarray(f))
                Fc = np.concatenate(fulls)
                Fc = np.where(np.isfinite(Fc), Fc, 1e9)
                Z = np.concatenate([Z, Zc])
                M = np.concatenate([M, Mc])
                V = np.concatenate([V, Vc])
                F = np.concatenate([F, Fc])
                L = np.concatenate([L, np.minimum(Fc, np.full(128, 1e9))])
                keep = np.argsort(F, kind="stable")[:192]
                Z, M, V, F, L = Z[keep], M[keep], V[keep], F[keep], L[keep]
                st = sc
            except Exception:
                break
            t_round = ctx.elapsed() - t_start

    n = Z.shape[0]
    if n > 64:
        try:
            order = np.argsort(F, kind="stable")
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
        except Exception:
            idx = np.argsort(F, kind="stable")[:64]
        Z, M, V, L = Z[idx], M[idx], V[idx], L[idx]

    return dict(z=Z, m=M, v=V, s=st, bestlow=L, use_low=nf is not None)

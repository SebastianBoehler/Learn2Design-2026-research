import numpy as np


def _gen(ctx, X, n, rng):
    lb, ub = np.asarray(ctx.lb, float), np.asarray(ctx.ub, float)
    mask = np.asarray(ctx.tuning_mask, bool)
    try:
        loss = np.array([e["loss"] for e in ctx.library], float)
        if len(loss) != len(X):
            loss = None
    except Exception:
        loss = None
    Xc = np.clip(X, lb, ub)
    span = np.maximum(ub - lb, 1e-12)
    u = np.clip((Xc - lb) / span, 1e-3, 1 - 1e-3)
    Z = np.log(u / (1 - u))
    if loss is not None:
        w = np.exp(-(loss - loss.min()) / (loss.std() + 1e-9))
    else:
        w = np.ones(len(Z))
    w = w / w.sum()
    mu = (w[:, None] * Z).sum(0)
    D = (Z - mu) * np.sqrt(w)[:, None]
    U, S, Vt = np.linalg.svd(D, full_matrices=False)
    k = int(min(24, len(S)))
    eps = rng.standard_normal((n, k))
    temp = 1.3
    Zs = mu + temp * (eps * S[:k]) @ Vt[:k]
    Zs = Zs + 0.25 * rng.standard_normal(Zs.shape)
    Zs = np.clip(Zs, -6.0, 6.0)
    Xs = lb + span / (1.0 + np.exp(-Zs))
    # tunings: resonant bound, sign from sample
    sg = np.where(Xs[:, mask] >= 0, 1.0, -1.0)
    Xs[:, mask] = np.clip(360.0 * sg, lb[mask], ub[mask])
    return Xs


def search(ctx):
    B = ctx.blocks
    Xs = B.starts()
    Xs = np.asarray(Xs)
    try:
        Xlib = np.asarray(ctx.transplant_all())
        Xg = _gen(ctx, Xlib, 192, ctx.rng)
        Xall = np.concatenate([Xs, Xg], axis=0)
    except Exception:
        Xall = Xs
    pool = B.pool(Xall)
    B.descend(pool, until=0.30, max_steps=30)
    B.cut(pool, 192)
    B.descend(pool, until=0.38, max_steps=60)
    B.cut(pool, 64)
    pool.full[:] = 1e9
    B.step(pool, nfreq=None)
    B.descend(pool, until=1.0, full_every=24, refresh_s=100)

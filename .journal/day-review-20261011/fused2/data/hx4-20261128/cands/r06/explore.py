import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    tm = S.tm
    rng = S.rng
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))
    z = np.asarray(pool.z, float).copy()
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    low = np.full(z.shape[0], 1e9)
    st = {"s": 0}

    nf = 10
    try:
        ctx.eval_z_lowfi(z[:64], 10)
    except Exception:
        nf = None

    def frac():
        return (ctx.elapsed() - S.T0) / S.total

    def step(lr, tscale):
        nonlocal z, m, v, low
        st["s"] += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if nf is not None:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        fa = np.concatenate(fs)
        f = np.where(np.isfinite(fa), fa, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        low = np.minimum(low, f)
        m, v, dr = ctx.adam(m, v, g, st["s"])
        dr = np.asarray(dr).copy()
        if tscale != 1.0:
            dr[:, tm] *= tscale
        z = np.clip(z - lr * dr, -14, 14)

    def cut(k):
        nonlocal z, m, v, low
        o = np.argsort(low, kind="stable")[:k]
        z, m, v, low = z[o], m[o], v[o], low[o]

    # phase A: successive halving on a time schedule, tunings frozen
    rungs = [0.06, 0.12, 0.18, 0.24]
    ri = 0
    while frac() < 0.30:
        step(0.1, 0.0)
        if ri < len(rungs) and frac() >= rungs[ri]:
            ri += 1
            if z.shape[0] > 192:
                cut(max(192, (z.shape[0] // 2 // 64) * 64))
    if z.shape[0] > 192:
        cut(192)

    comp = {}
    for i, key in enumerate(ctx.keys):
        comp.setdefault(str(key).split("|")[0], []).append(i)
    groups = [np.array(ix) for ix in comp.values()]

    # phase B: unfrozen descent with water-cycle respawn
    k = 0
    t_end = 0.62
    t_resp = 0.54
    while frac() < t_end:
        step(S.lr_now(), 1.0)
        k += 1
        if k % 25 == 0 and frac() < t_resp:
            n = z.shape[0]
            nb = n // 4
            o = np.argsort(low, kind="stable")
            top = o[:max(32, n // 4)]
            bad = o[-nb:]
            w = 1.0 / (1.0 + np.arange(len(top)))
            w = w / w.sum()
            for j, b in enumerate(bad):
                a = top[rng.choice(len(top), p=w)]
                if j % 2 == 0:
                    child = z[a] + 0.15 * rng.standard_normal(z.shape[1])
                else:
                    c = top[rng.choice(len(top), p=w)]
                    child = z[a].copy()
                    for gi in groups:
                        if rng.random() < 0.5:
                            child[gi] = z[c][gi]
                z[b] = np.clip(child, -14, 14)
                m[b] = m[a]
                v[b] = v[a]
                low[b] = 1e9

    # final: guarded full rerank, then 48 best + 16 most diverse
    if frac() < 0.70:
        fs = []
        for i in range(0, z.shape[0], 64):
            f, _ = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
        low = np.minimum(low, f)
    else:
        f = low.copy()
    o = np.argsort(f, kind="stable")
    sel = list(o[:48])
    rest = [i for i in o[48:] if f[i] < 1e8]
    if rest:
        rest = np.array(rest)
        dmin = np.min(np.linalg.norm(z[rest][:, None, :] - z[sel][None, :, :], axis=2), axis=1)
        for _ in range(16):
            if len(rest) == 0:
                break
            j = int(np.argmax(dmin))
            sel.append(int(rest[j]))
            dn = np.linalg.norm(z[rest] - z[rest[j]], axis=1)
            dmin = np.minimum(dmin, dn)
            keep = np.arange(len(rest)) != j
            rest, dmin = rest[keep], dmin[keep]
    sel = np.array(sel[:64])
    return dict(z=z[sel], m=m[sel], v=v[sel], s=st["s"], bestlow=low[sel],
                use_low=nf is not None)

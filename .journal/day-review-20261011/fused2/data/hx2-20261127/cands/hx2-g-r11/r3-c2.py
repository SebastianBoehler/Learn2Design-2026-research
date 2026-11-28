import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    span = np.maximum(ub - lb, 1e-12)

    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb, ub)
    Z_all = np.asarray(ctx.to_z(X), float)
    n = Z_all.shape[0]
    pad = (-n) % 64
    if pad:
        Z_all = np.concatenate([Z_all, Z_all[:pad]], axis=0)

    def ev(Z, mask_tuning):
        fs, gs = [], []
        for i in range(0, Z.shape[0], 256):
            f, g = ctx.eval_z(Z[i:i + 256])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.concatenate(gs), nan=0.0, posinf=0.0, neginf=0.0)
        if mask_tuning:
            g[:, tm] = 0.0
        return f, g

    f0, _ = ev(Z_all, False)
    order = np.argsort(f0)

    def pick(fvals, Zs, k):
        # best-first selection skipping near-duplicate rows (non-tuning dims)
        ordr = np.argsort(fvals)
        Xs = np.asarray(ctx.to_x(Zs), float)
        Q = ((Xs - lb) / span)[:, ~tm]
        chosen = []
        for i in ordr:
            if len(chosen) >= k:
                break
            dup = False
            if chosen:
                d = np.sqrt(np.mean((Q[chosen] - Q[i]) ** 2, axis=1))
                dup = bool((d < 1e-3).any())
            if not dup:
                chosen.append(i)
        if len(chosen) < k:
            rest = [i for i in ordr if i not in set(chosen)]
            chosen += rest[:k - len(chosen)]
        return np.array(chosen[:k])

    k0 = min(512, Z_all.shape[0])
    k0 = max(64, (k0 // 64) * 64)
    idx = pick(f0, Z_all, k0)
    Z = Z_all[idx].copy()
    Zb = Z.copy()
    fb = f0[idx].copy()
    M = np.zeros_like(Z)
    V = np.zeros_like(Z)

    t0 = ctx.elapsed()
    T = max(ctx.remaining(), 1.0)
    stages = [
        (0.00, 512, False, 1.0),
        (0.12, 256, False, 1.0),
        (0.24, 128, False, 1.0),
        (0.35, 128, True, 0.5),
        (0.55, 64, True, 0.4),
        (0.80, 64, True, 0.25),
    ]
    cur = 0
    s = 0
    while True:
        frac = (ctx.elapsed() - t0) / T
        nxt = cur
        while nxt + 1 < len(stages) and frac >= stages[nxt + 1][0]:
            nxt += 1
        if nxt != cur:
            cur = nxt
            k = min(stages[cur][1], Z.shape[0])
            k = max(64, (k // 64) * 64)
            sel = pick(fb, Zb, k)
            Z = Zb[sel].copy()
            Zb = Zb[sel].copy()
            fb = fb[sel].copy()
            M = np.zeros_like(Z)
            V = np.zeros_like(Z)
        free = stages[cur][2]
        mult = stages[cur][3]
        s += 1
        f, g = ev(Z, not free)
        imp = f < fb
        if imp.any():
            Zb[imp] = Z[imp]
            fb[imp] = f[imp]
        bad = (f >= 1000.0) & (fb < 1000.0)
        if free:
            bad |= f > fb + 0.3
        if bad.any():
            Z[bad] = Zb[bad]
            M[bad] = 0.0
            V[bad] = 0.0
            g[bad] = 0.0
        M, V, d = ctx.adam(M, V, g, s)
        lr = ctx.lr(int(min(max(frac, 0.0), 1.0) * 1000), 1000) * mult
        lrv = np.full(Z.shape[1], lr)
        if free:
            lrv[tm] *= 0.3
        Z = Z - lrv[None, :] * d

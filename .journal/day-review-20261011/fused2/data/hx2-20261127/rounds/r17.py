import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)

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

    # raw screen of all transplants
    f0, _ = ev(Z_all, False)
    order = np.argsort(f0)

    k0 = min(1024, Z_all.shape[0])
    k0 = max(64, (k0 // 64) * 64)
    idx = order[:k0]
    Z = Z_all[idx].copy()
    Zb = Z.copy()
    fb = f0[idx].copy()
    M = np.zeros_like(Z)
    V = np.zeros_like(Z)

    t0 = ctx.elapsed()
    T = max(ctx.remaining(), 1.0)
    # (start fraction, rows, tunings free, lr multiplier)
    stages = [
        (0.00, 1024, False, 1.0),
        (0.06, 512, False, 1.0),
        (0.14, 256, False, 1.0),
        (0.25, 128, False, 1.0),
        (0.36, 128, True, 0.5),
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
            sel = np.argsort(fb)[:k]
            # resume from each row's best-ever state
            Z = Zb[sel].copy()
            Zb = Zb[sel].copy()
            fb = fb[sel].copy()
            M = M[sel].copy()
            V = V[sel].copy()
        free = stages[cur][2]
        mult = stages[cur][3]
        s += 1
        f, g = ev(Z, not free)
        imp = f < fb
        if imp.any():
            Zb[imp] = Z[imp]
            fb[imp] = f[imp]
        M, V, d = ctx.adam(M, V, g, s)
        lr = ctx.lr(int(min(max(frac, 0.0), 1.0) * 1000), 1000) * mult
        Z = Z - lr * d

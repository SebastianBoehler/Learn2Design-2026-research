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

    def ev(Z, frozen):
        fs, gs = [], []
        for i in range(0, Z.shape[0], 256):
            f, g = ctx.eval_z(Z[i:i + 256])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.concatenate(gs), nan=0.0, posinf=0.0, neginf=0.0)
        rows = np.where(frozen)[0]
        if rows.size:
            sub = g[rows]
            sub[:, tm] = 0.0
            g[rows] = sub
        return f, g

    f0, _ = ev(Z_all, np.zeros(Z_all.shape[0], bool))
    order = np.argsort(f0)

    k0 = min(512, Z_all.shape[0])
    k0 = max(64, (k0 // 64) * 64)
    idx = order[:k0]
    Z = Z_all[idx].copy()
    Zb = Z.copy()
    fb = f0[idx].copy()
    M = np.zeros_like(Z)
    V = np.zeros_like(Z)
    fr = np.ones(Z.shape[0], bool)

    t0 = ctx.elapsed()
    T = max(ctx.remaining(), 1.0)
    # (start fraction, rows, mode, lr multiplier)
    stages = [
        (0.00, 512, "frozen", 1.0),
        (0.12, 256, "frozen", 1.0),
        (0.24, 128, "frozen", 1.0),
        (0.35, 128, "hedge", 0.5),
        (0.55, 64, "free", 0.4),
        (0.80, 64, "free", 0.25),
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
            mode = stages[cur][2]
            if mode == "hedge":
                sel = np.argsort(fb)[:64]
                if sel.size < 64:
                    sel = np.resize(sel, 64)
                Zs = Zb[sel].copy()
                fs_ = fb[sel].copy()
                Z = np.concatenate([Zs, Zs], axis=0)
                Zb = Z.copy()
                fb = np.concatenate([fs_, fs_])
                M = np.zeros_like(Z)
                V = np.zeros_like(Z)
                fr = np.concatenate([np.ones(64, bool), np.zeros(64, bool)])
            else:
                k = min(stages[cur][1], Z.shape[0])
                k = max(64, (k // 64) * 64)
                sel = np.argsort(fb)[:k]
                Z = Zb[sel].copy()
                Zb = Zb[sel].copy()
                fb = fb[sel].copy()
                M = M[sel].copy()
                V = V[sel].copy()
                fr = fr[sel].copy()
                if mode == "free" and cur == 4 and False:
                    pass
        s += 1
        f, g = ev(Z, fr)
        imp = f < fb
        if imp.any():
            Zb[imp] = Z[imp]
            fb[imp] = f[imp]
        M, V, d = ctx.adam(M, V, g, s)
        lr = ctx.lr(int(min(max(frac, 0.0), 1.0) * 1000), 1000) * stages[cur][3]
        Z = Z - lr * d

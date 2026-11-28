import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    dim = ctx.dim
    clipv = np.where(tm, 14.0, 8.0)

    def cl(Z):
        return np.clip(Z, -clipv, clipv)

    def clean(f):
        f = np.asarray(f, float)
        return np.where(np.isfinite(f), f, 1e9)

    Xall = np.asarray(ctx.transplant_all(), float)
    Zall = cl(np.asarray(ctx.to_z(Xall), float))
    Zall = np.where(tm[None, :], Zall, np.clip(Zall, -6.0, 6.0))
    n = len(Zall)
    pad = (-n) % 64
    if pad:
        Zp = np.concatenate([Zall, np.repeat(Zall[:1], pad, axis=0)], 0)
    else:
        Zp = Zall
    F = []; G = []
    for i in range(0, len(Zp), 64):
        f, g = ctx.eval_z(Zp[i:i + 64])
        F.append(clean(f)); G.append(np.nan_to_num(np.asarray(g, float)))
    F = np.concatenate(F)[:n]; G = np.concatenate(G)[:n]
    order = np.argsort(F)
    D = 8
    idx = order[:D]
    if len(idx) < D:
        idx = np.resize(idx, D)
    z = Zall[idx].copy(); f = F[idx].copy(); g = G[idx].copy()
    m = np.zeros_like(z); v = np.zeros_like(z)
    scale = np.full(D, 0.1)
    t = 0
    cur_D = D
    ctx.log("screen best", float(f.min()))

    while True:
        frac = ctx.elapsed() / float(ctx.budget)
        wantD = 8 if frac < 0.45 else (4 if frac < 0.75 else 2)
        if wantD < cur_D:
            o = np.argsort(f)[:wantD]
            z, f, g, m, v, scale = z[o], f[o], g[o], m[o], v[o], scale[o]
            cur_D = wantD
        K = 64 // cur_D
        alph = np.geomspace(0.02, 10.0, K)
        tf = 0.05 if frac > 0.85 else 0.0
        gm = g * np.where(tm, tf, 1.0)[None, :]
        t += 1
        m, v, d = ctx.adam(m, v, gm, t)
        d = np.asarray(d, float) * np.where(tm, tf, 1.0)[None, :]
        trial = z[:, None, :] - (scale[:, None, None] * alph[None, :, None]) * d[:, None, :]
        trial = cl(trial).reshape(cur_D * K, dim)
        fm, gr = ctx.eval_z(trial)
        fm = clean(fm).reshape(cur_D, K)
        gr = np.nan_to_num(np.asarray(gr, float)).reshape(cur_D, K, dim)
        for i in range(cur_D):
            j = int(np.argmin(fm[i]))
            if fm[i, j] < f[i]:
                z[i] = trial.reshape(cur_D, K, dim)[i, j]
                f[i] = fm[i, j]
                g[i] = gr[i, j]
                if j >= K - 2:
                    scale[i] = min(scale[i] * 1.6, 5.0)
                elif j <= 1:
                    scale[i] = max(scale[i] * 0.6, 1e-4)
            else:
                scale[i] = max(scale[i] * 0.3, 1e-4)
                m[i] *= 0.5
        if t % 50 == 0:
            ctx.log("t", t, "best", float(f.min()), "D", cur_D)

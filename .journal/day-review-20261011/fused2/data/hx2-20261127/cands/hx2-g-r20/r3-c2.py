import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    dim = ctx.dim
    clipv = np.where(tm, 14.0, 8.0)
    fm_free = np.where(tm, 0.0, 1.0)

    def cl(Z):
        return np.clip(Z, -clipv, clipv)

    def clean(f):
        f = np.asarray(f, float)
        return np.where(np.isfinite(f), f, 1e9)

    def ev(Z):
        Z = np.asarray(Z, float)
        n = len(Z)
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, np.repeat(Z[:1], pad, axis=0)], 0)
        F = []; G = []
        for i in range(0, len(Z), 64):
            f, g = ctx.eval_z(Z[i:i + 64])
            F.append(clean(f)); G.append(np.nan_to_num(np.asarray(g, float)))
        return np.concatenate(F)[:n], np.concatenate(G)[:n]

    Xall = np.asarray(ctx.transplant_all(), float)
    Z0 = cl(np.asarray(ctx.to_z(Xall), float))
    Z0 = np.where(tm[None, :], Z0, np.clip(Z0, -6.0, 6.0))

    TOTAL = 102
    state = {"s": 0}

    def stage(Z, steps):
        n = len(Z)
        m = np.zeros_like(Z); v = np.zeros_like(Z)
        bz = Z.copy(); bf = np.full(n, np.inf); bg = np.zeros_like(Z)
        for _ in range(steps):
            f, g = ev(Z)
            better = f < bf
            bz[better] = Z[better]; bf[better] = f[better]; bg[better] = g[better]
            state["s"] += 1
            m, v, d = ctx.adam(m, v, g * fm_free[None, :], state["s"])
            Z = cl(Z - ctx.lr(min(state["s"], TOTAL), TOTAL) * np.asarray(d, float) * fm_free[None, :])
        f, g = ev(Z)
        better = f < bf
        bz[better] = Z[better]; bf[better] = f[better]; bg[better] = g[better]
        return bz, bf, bg

    state["s"] = 0
    z, f, g = stage(Z0, 10)
    o = np.argsort(f)[:192]
    state["s"] = 10
    z, f, g = stage(z[o], 30)
    o = np.argsort(f)[:48]
    state["s"] = 40
    z, f, g = stage(z[o], 60)
    o = np.argsort(f)
    z, f, g = z[o], f[o], g[o]
    ctx.log("screen best", float(f[0]))

    cur_D = 16
    z = z[:cur_D].copy(); f = f[:cur_D].copy(); g = g[:cur_D].copy()
    zb = z.copy(); fb = f.copy(); gb = g.copy()
    stall = np.zeros(cur_D, int)
    m = np.zeros_like(z); v = np.zeros_like(z)
    t = 0

    while True:
        frac = min(ctx.elapsed() / float(ctx.budget), 1.0)
        wantD = 16 if frac < 0.4 else (8 if frac < 0.65 else (4 if frac < 0.85 else 2))
        if wantD < cur_D:
            o = np.argsort(fb)[:wantD]
            z, f, g, m, v = z[o], f[o], g[o], m[o], v[o]
            zb, fb, gb, stall = zb[o], fb[o], gb[o], stall[o]
            cur_D = wantD
        K = 64 // cur_D
        base = 0.2 - 0.17 * frac
        mult = np.geomspace(0.25, 2.5, K)
        t += 1
        m, v, d = ctx.adam(m, v, g * fm_free[None, :], t)
        d = np.asarray(d, float)
        tun = np.ones((cur_D, K, dim)) * fm_free[None, None, :]
        if frac > 0.88:
            for k in range(1, K, 2):
                tun[:, k, :] = np.where(tm, 0.03, 1.0)[None, :]
        step = (base * mult[None, :, None]) * d[:, None, :] * tun
        trial = cl(z[:, None, :] - step).reshape(cur_D * K, dim)
        fv, gr = ctx.eval_z(trial)
        fv = clean(fv).reshape(cur_D, K)
        gr = np.nan_to_num(np.asarray(gr, float)).reshape(cur_D, K, dim)
        tr = trial.reshape(cur_D, K, dim)
        for i in range(cur_D):
            j = int(np.argmin(fv[i]))
            z[i] = tr[i, j]; f[i] = fv[i, j]; g[i] = gr[i, j]
            if f[i] < fb[i]:
                zb[i] = z[i]; fb[i] = f[i]; gb[i] = g[i]; stall[i] = 0
            else:
                stall[i] += 1
                if stall[i] >= 40:
                    z[i] = zb[i]; f[i] = fb[i]; g[i] = gb[i]
                    m[i] = 0.0; v[i] = 0.0; stall[i] = 0
        if t % 50 == 0:
            ctx.log("t", t, "best", float(fb.min()), "D", cur_D)

import numpy as np


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    rng = ctx.rng
    B = float(ctx.budget)
    comps = [k.split("|")[0] for k in ctx.keys]
    uc = sorted(set(comps))
    cidx = {c: i for i, c in enumerate(uc)}
    cid = np.array([cidx[c] for c in comps])
    nc = len(uc)
    tmask = np.asarray(ctx.tuning_mask, bool)

    def ev(X):
        X = np.asarray(X, float)
        n = len(X)
        pad = (-n) % 64
        if pad:
            X = np.concatenate([X, np.repeat(X[:1], pad, 0)], 0)
        out = []
        for i in range(0, len(X), 64):
            m, _ = ctx.eval_x(X[i:i + 64])
            out.append(np.asarray(m, float))
        m = np.nan_to_num(np.concatenate(out), nan=1e6, posinf=1e6)
        return m[:n]

    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb, ub)
    # variant: snap near-resonant tunings exactly onto the resonance lattice
    Xs = X0.copy()
    t = Xs[:, tmask]
    r = np.round(t / 180.0) * 180.0
    near = np.abs(t - r) < 1.0
    t = np.where(near, r, t)
    Xs[:, tmask] = np.clip(t, lb[tmask], ub[tmask])
    X = np.concatenate([X0, Xs], 0)
    m = ev(X)

    P = 256

    def keep(X, m):
        o = np.argsort(m)
        seen = set()
        sel = []
        for i in o:
            key = round(float(m[i]), 4)
            if key in seen and m[i] < 900:
                continue
            seen.add(key)
            sel.append(i)
            if len(sel) >= P:
                break
        sel = np.array(sel)
        return X[sel], m[sel]

    PX, Pm = keep(X, m)
    ctx.log("init best", float(Pm[0]), "pool", len(Pm))

    # stage A: crossover screening
    tA = 0.38 * B
    while ctx.elapsed() < tA:
        n = len(PX)
        top = min(n, 96)
        w = np.exp(-np.arange(top) / 24.0)
        w /= w.sum()
        K = 256
        npar = 3
        par = rng.choice(top, size=(K, npar), p=w)
        pick = rng.integers(0, npar, size=(K, nc))
        # parent chosen per component
        sel = np.take_along_axis(par, pick, axis=1)  # (K, nc)
        sel_k = sel[:, cid]  # (K, dim)
        C = PX[sel_k, np.arange(dim)[None, :]]
        # mutation of non-tuning parameters on a random subset of components
        mc = rng.random((K, nc)) < 0.12
        mk = mc[:, cid] & (~tmask)[None, :]
        noise = rng.normal(0, 0.06, size=(K, dim)) * span
        C = np.where(mk, C + noise, C)
        C = np.clip(C, lb, ub)
        cm = ev(C)
        PX, Pm = keep(np.concatenate([PX, C], 0), np.concatenate([Pm, cm]))
    ctx.log("after crossover best", float(Pm[0]))

    # stage B: time-sliced Adam halving
    def run(Xr, t_end, t_start):
        z = ctx.to_z(Xr)
        mm = np.zeros_like(z)
        vv = np.zeros_like(z)
        s = 0
        cur = np.full(len(z), 1e6)
        while ctx.elapsed() < t_end:
            s += 1
            f, g = ctx.eval_z(z)
            cur = np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6)
            g = np.nan_to_num(np.asarray(g, float))
            frac = (ctx.elapsed() - t_start) / max(t_end - t_start, 1e-6)
            lr = ctx.lr(int(min(max(frac, 0), 1) * 1000), 1000)
            mm, vv, d = ctx.adam(mm, vv, g, s)
            z = z - lr * d
        return z, cur

    cur_t = ctx.elapsed()
    X1 = PX[:256]
    if len(X1) % 64:
        X1 = np.concatenate([X1, np.repeat(X1[:1], (-len(X1)) % 64, 0)], 0)
    t1 = cur_t + 0.30 * (B - cur_t)
    z1, f1 = run(X1, t1, cur_t)
    o = np.argsort(f1)[:64]
    X2 = np.asarray(ctx.to_x(z1))[o]
    t2 = t1 + 0.45 * (B - t1)
    z2, f2 = run(X2, t2, t1)
    o = np.argsort(f2)[:16]
    X3 = np.asarray(ctx.to_x(z2))[o]
    X3 = np.concatenate([X3] * 4, 0)
    # final: restart lr schedule on the best 16 (duplicated to fill 64 rows)
    z3, f3 = run(X3, B * 10.0, t2)
    return

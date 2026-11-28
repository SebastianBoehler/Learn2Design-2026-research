import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    dim = ctx.dim
    T0 = ctx.remaining()
    eps = 0.005
    rng = ctx.rng

    comps = [k.split("|")[0] for k in ctx.keys]
    uniq = {}
    for i, c in enumerate(comps):
        uniq.setdefault(c, []).append(i)
    groups = [np.array(v) for v in uniq.values()]

    def ev(X):
        n = len(X)
        p = (-n) % 64
        Xp = np.concatenate([X, X[-1:].repeat(p, 0)], 0) if p else X
        f, g = ctx.eval_x(Xp)
        f = np.nan_to_num(np.asarray(f, float)[:n], nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float)[:n])
        return f, g

    def snap(X, tol=None):
        Y = X.copy()
        t = Y[:, tm]
        r = np.round(t / 180.0) * 180.0
        r = np.clip(r, lb[tm] + eps, ub[tm] - eps)
        if tol is not None:
            r = np.where(np.abs(t - r) <= tol, r, t)
        Y[:, tm] = r
        return Y

    def locked_mask(X):
        L = np.zeros(X.shape, bool)
        t = X[:, tm]
        r = np.clip(np.round(t / 180.0) * 180.0, lb[tm] + eps, ub[tm] - eps)
        L[:, tm] = np.abs(t - r) <= 0.02
        return L

    # ---- screening: raw, fully snapped, partially snapped transplants
    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb + 1e-9, ub - 1e-9)
    cands = [X0, snap(X0), snap(X0, tol=3.0)]
    fs = [ev(C)[0] for C in cands]
    F = np.stack(fs, 0)
    best_v = np.argmin(F, 0)
    idx = np.arange(len(X0))
    pf = F[best_v, idx]
    pool = np.stack(cands, 0)[best_v, idx]
    order = np.argsort(pf)

    try:
        lib = ctx.library
        tops = [e["topology"] for e in lib] if len(lib) == len(X0) else [i for i in range(len(X0))]
    except Exception:
        tops = [i for i in range(len(X0))]

    n1 = min(384, (len(order) // 64) * 64) or len(order)
    cap = 4
    cnt = {}
    chosen = []
    rest = []
    for i in order:
        c = cnt.get(tops[i], 0)
        if c < cap:
            chosen.append(i)
            cnt[tops[i]] = c + 1
        else:
            rest.append(i)
        if len(chosen) >= n1:
            break
    if len(chosen) < n1:
        chosen += rest[: n1 - len(chosen)]
    sel = np.array(chosen[:n1])
    X = pool[sel].copy()
    bf = pf[sel].copy()
    bX = X.copy()
    m = np.zeros_like(X)
    v = np.zeros_like(X)
    st = {"t": 0, "L": locked_mask(X)}
    ctx.log("screen best", float(pf.min()), "n", len(pf), "variant counts",
            [int((best_v == j).sum()) for j in range(3)],
            "mean locked", float(st["L"][:, tm].mean()))

    def step(X, bf, bX, m, v):
        f, g = ev(X)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bX[imp] = X[imp]
        jac = (X - lb) * (ub - X) / (ub - lb)
        jac = np.maximum(jac, 1e-6)
        gc = g.copy()
        gc[:, tm] = g[:, tm] / jac[:, tm]
        st["t"] += 1
        m, v, d = ctx.adam(m, v, gc, st["t"])
        d = np.asarray(d, float)
        P = 1.0 - ctx.remaining() / T0
        P = min(max(P, 0.0), 1.0)
        lr_z = 0.15 * (1 - P) + 0.02
        lr_t = 0.05 * (1 - P) + 0.002
        z = np.asarray(ctx.to_z(X), float)
        z = z - lr_z * d
        Xn = np.asarray(ctx.to_x(z), float)
        xt = np.clip(X[:, tm] - lr_t * d[:, tm], lb[tm] + 1e-4, ub[tm] - 1e-4)
        Lt = st["L"][:, tm]
        xt = np.where(Lt, X[:, tm], xt)
        Xn[:, tm] = xt
        return Xn, bf, bX, m, v

    def narrow(X, bf, bX, m, v, k):
        o = np.argsort(bf)[:k]
        st["L"] = st["L"][o].copy()
        return bX[o].copy(), bf[o].copy(), bX[o].copy(), m[o].copy(), v[o].copy()

    # ---- stage 1 and 2: halving by time, resonant tunings frozen
    for frac, k in ((0.70, 128), (0.40, 64)):
        k = min(k, len(X))
        while ctx.remaining() > T0 * frac:
            X, bf, bX, m, v = step(X, bf, bX, m, v)
        X, bf, bX, m, v = narrow(X, bf, bX, m, v, k)
        ctx.log("stage", frac, "best", float(bf.min()))

    # ---- stage 3: release locks, refine with stall-triggered crossover
    st["L"][:] = False
    m[:] = 0.0
    v[:] = 0.0
    st["t"] = 0
    last = float(bf.min())
    it = 0
    nrep = max(8, len(X) // 4)
    while True:
        X, bf, bX, m, v = step(X, bf, bX, m, v)
        it += 1
        if it % 60 == 0:
            cur = float(bf.min())
            if last - cur < 1e-3:
                o = np.argsort(bf)
                top = o[: max(4, len(X) // 4)]
                worst = o[-nrep:]
                for w in worst:
                    a, b = rng.choice(top, 2, replace=False)
                    child = bX[a].copy()
                    for gidx in groups:
                        if rng.random() < 0.5:
                            child[gidx] = bX[b][gidx]
                    z = np.asarray(ctx.to_z(child[None]), float)
                    z = z + 0.05 * rng.standard_normal(z.shape)
                    cx = np.asarray(ctx.to_x(z), float)[0]
                    cx[tm] = child[tm]
                    X[w] = cx
                    bX[w] = cx
                    bf[w] = 1e9
                    m[w] = 0.0
                    v[w] = 0.0
            last = cur
            ctx.log("it", it, "best", cur)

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

    def gconv(X, g):
        jac = np.maximum((X - lb) * (ub - X) / (ub - lb), 1e-6)
        gc = g.copy()
        gc[:, tm] = g[:, tm] / jac[:, tm]
        return gc

    def snap(X, tol=None):
        Y = X.copy()
        t = Y[:, tm]
        r = np.round(t / 180.0) * 180.0
        r = np.clip(r, lb[tm] + eps, ub[tm] - eps)
        if tol is not None:
            r = np.where(np.abs(t - r) <= tol, r, t)
        Y[:, tm] = r
        return Y

    # ---- screening: raw, fully snapped, partially snapped transplants
    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb + 1e-9, ub - 1e-9)
    cands = [X0, snap(X0), snap(X0, tol=3.0)]
    F = np.stack([ev(C)[0] for C in cands], 0)
    best_v = np.argmin(F, 0)
    idx = np.arange(len(X0))
    pf = F[best_v, idx]
    pool = np.stack(cands, 0)[best_v, idx]
    order = np.argsort(pf)

    try:
        lib = ctx.library
        tops = [e["topology"] for e in lib] if len(lib) == len(X0) else list(range(len(X0)))
    except Exception:
        tops = list(range(len(X0)))

    n1 = min(256, (len(order) // 64) * 64) or len(order)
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
    Xs = pool[sel].copy()
    f0, g0 = ev(Xs)
    n = len(Xs)
    S = {
        "X": Xs, "f": f0, "g": gconv(Xs, g0),
        "m": np.zeros_like(Xs), "v": np.zeros_like(Xs),
        "st": np.ones(n), "sz": np.ones(n),
    }
    tcount = {"t": 0}
    ctx.log("screen best", float(pf.min()), "n", len(pf), "variants",
            [int((best_v == j).sum()) for j in range(3)])

    def iterate():
        P = min(max(1.0 - ctx.remaining() / T0, 0.0), 1.0)
        lr_z = 0.15 * (1 - P) + 0.02
        lr_t = 0.02 * (1 - P) + 0.001
        base = S["X"]
        tcount["t"] += 1
        m2, v2, d = ctx.adam(S["m"], S["v"], S["g"], tcount["t"])
        m2 = np.asarray(m2, float)
        v2 = np.asarray(v2, float)
        d = np.asarray(d, float)
        z = np.asarray(ctx.to_z(base), float)
        z = z - (lr_z * S["sz"])[:, None] * d
        cand = np.asarray(ctx.to_x(z), float)
        cand[:, tm] = np.clip(base[:, tm] - (lr_t * S["st"])[:, None] * d[:, tm],
                              lb[tm] + 1e-4, ub[tm] - 1e-4)
        f, g = ev(cand)
        imp = f < S["f"]
        gcn = gconv(cand, g)
        S["X"][imp] = cand[imp]
        S["f"] = np.where(imp, f, S["f"])
        S["g"][imp] = gcn[imp]
        S["m"][imp] = m2[imp]
        S["v"][imp] = v2[imp]
        S["st"] = np.where(imp, np.minimum(1.0, S["st"] * 1.3), np.maximum(S["st"] * 0.5, 1.0 / 512))
        S["sz"] = np.where(imp, np.minimum(1.0, S["sz"] * 1.3), np.maximum(S["sz"] * 0.7, 1.0 / 64))

    def narrow(k):
        o = np.argsort(S["f"])[:k]
        for key in S:
            S[key] = S[key][o].copy()

    # ---- stages 1 and 2: halving by time
    for frac, k in ((0.70, 128), (0.40, 64)):
        k = min(k, len(S["X"]))
        while ctx.remaining() > T0 * frac:
            iterate()
        narrow(k)
        ctx.log("stage", frac, "best", float(S["f"].min()))

    # ---- stage 3: refine with stall-triggered component crossover
    last = float(S["f"].min())
    it = 0
    while True:
        iterate()
        it += 1
        if it % 60 == 0:
            cur = float(S["f"].min())
            if last - cur < 1e-3:
                o = np.argsort(S["f"])
                nrep = max(8, len(o) // 4)
                top = o[: max(4, len(o) // 4)]
                worst = o[-nrep:]
                kids = []
                for w in worst:
                    a, b = rng.choice(top, 2, replace=False)
                    child = S["X"][a].copy()
                    for gidx in groups:
                        if rng.random() < 0.5:
                            child[gidx] = S["X"][b][gidx]
                    z = np.asarray(ctx.to_z(child[None]), float)
                    z = z + 0.05 * rng.standard_normal(z.shape)
                    cx = np.asarray(ctx.to_x(z), float)[0]
                    cx[tm] = child[tm]
                    kids.append(cx)
                kids = np.array(kids)
                fk, gk = ev(kids)
                S["X"][worst] = kids
                S["f"][worst] = fk
                S["g"][worst] = gconv(kids, gk)
                S["m"][worst] = 0.0
                S["v"][worst] = 0.0
                S["st"][worst] = 1.0
                S["sz"][worst] = 1.0
            last = cur
            ctx.log("it", it, "best", cur)

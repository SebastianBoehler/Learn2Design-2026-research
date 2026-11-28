import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    r = ub - lb
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    eps = 1e-4
    lo_x = lb + eps * r
    hi_x = ub - eps * r

    def clipx(X):
        return np.minimum(np.maximum(X, lo_x), hi_x)

    def ev(X):
        n = len(X)
        m = (-n) % 64
        if m:
            X = np.concatenate([X, np.tile(X[:1], (m, 1))], 0)
        f, g = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6, neginf=1e6)[:n]
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)[:n]
        return f, g

    def snap(X):
        X = np.array(X, float)
        S = np.clip(np.round(X[:, tm] / 180.0) * 180.0, lb[tm], ub[tm])
        X[:, tm] = S
        return X

    A = snap(np.asarray(ctx.transplant_all(), float))
    A = clipx(A) if False else A
    # keep tunings exactly on resonance; clip only non-tuning columns
    A[:, ~tm] = np.minimum(np.maximum(A[:, ~tm], lo_x[~tm]), hi_x[~tm])
    f0 = np.concatenate([ev(A[i:i + 512])[0] for i in range(0, len(A), 512)])
    order = np.argsort(f0)
    P = 256
    idx = order[np.arange(P) % len(order)]
    X = A[idx].copy()
    F, G = ev(X)

    dl0 = 0.02
    D = np.full((P, dim), dl0)
    D[:, tm] = 0.0
    dmin = np.full(dim, 1e-5)
    dmax = np.full(dim, 0.1)
    dmin[tm] = 0.0
    dmax[tm] = 0.0

    # blocks by component
    comps = [k.split("|")[0] for k in ctx.keys]
    uniq = {}
    blk = np.array([uniq.setdefault(c, len(uniq)) for c in comps])
    nb = len(uniq)
    rng = ctx.rng
    released = False
    it = 0
    nonT = ~tm

    while True:
        it += 1
        if (not released) and ctx.remaining() < 0.2 * ctx.budget:
            released = True
            dmin[tm] = 2e-6
            dmax[tm] = 2e-5
            D[:, tm] = 2e-5
        Xn = X - np.sign(G) * D * r
        Xn[:, nonT] = np.minimum(np.maximum(Xn[:, nonT], lo_x[nonT]), hi_x[nonT])
        Xn[:, tm] = np.clip(Xn[:, tm], lb[tm], ub[tm])
        Fn, Gn = ev(Xn)
        acc = Fn < F
        sg = np.sign(G * Gn)
        Dn = np.where(sg > 0, D * 1.2, np.where(sg < 0, D * 0.5, D))
        Dn = np.where(acc[:, None], Dn, D * 0.5)
        D = np.minimum(np.maximum(Dn, dmin), dmax)
        X = np.where(acc[:, None], Xn, X)
        G = np.where(acc[:, None], Gn, G)
        F = np.where(acc, Fn, F)

        if it % 40 == 0:
            o = np.argsort(F)
            q = P // 4
            top = o[:P // 2]
            worst = o[-q:]
            for w in worst:
                a, b = rng.choice(top, 2, replace=False)
                pick = rng.random(nb) < 0.5
                mask = pick[blk]
                child = np.where(mask, X[a], X[b])
                mut = (rng.random(dim) < 0.02) & nonT
                child = child + mut * rng.normal(0, 0.05, dim) * r
                child[nonT] = np.minimum(np.maximum(child[nonT], lo_x[nonT]), hi_x[nonT])
                X[w] = child
                D[w] = dl0
                D[w, tm] = 2e-5 if released else 0.0
            F, G = ev(X)
            ctx.log("it", it, "best pop", float(F.min()), "median", float(np.median(F)))

import numpy as np

def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    r = ub - lb
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    nonT = ~tm
    eps = 1e-4
    lo_x = lb + eps * r
    hi_x = ub - eps * r
    rng = ctx.rng

    def ev(X):
        X = np.asarray(X, float)
        n = len(X)
        Fs, Gs = [], []
        for i in range(0, n, 256):
            C = X[i:i + 256]
            k = len(C)
            m = (-k) % 64
            if m:
                C = np.concatenate([C, np.tile(C[:1], (m, 1))], 0)
            f, g = ctx.eval_x(C)
            Fs.append(np.asarray(f, float)[:k])
            Gs.append(np.asarray(g, float)[:k])
        f = np.nan_to_num(np.concatenate(Fs), nan=1e6, posinf=1e6, neginf=1e6)
        g = np.nan_to_num(np.concatenate(Gs), nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    def fix(X):
        X = np.array(X, float)
        X[:, nonT] = np.minimum(np.maximum(X[:, nonT], lo_x[nonT]), hi_x[nonT])
        X[:, tm] = np.minimum(np.maximum(X[:, tm], lb[tm]), ub[tm])
        return X

    # all transplants, tunings kept exactly as the donor has them
    A = fix(np.asarray(ctx.transplant_all(), float))
    if len(A) < 256:
        A = np.concatenate([A] * (256 // len(A) + 1), 0)
    X = A
    F, G = ev(X)
    P = len(X)

    dl0 = 0.02
    D = np.full((P, dim), dl0)
    D[:, tm] = 0.0
    dmin = np.full(dim, 1e-5)
    dmax = np.full(dim, 0.1)
    dmin[tm] = 0.0
    dmax[tm] = 0.0
    stall = np.zeros(P, int)

    comps = [k.split("|")[0] for k in ctx.keys]
    uniq = {}
    blk = np.array([uniq.setdefault(c, len(uniq)) for c in comps])
    nb = len(uniq)

    stage = 0
    it = 0
    released = False

    def cull(k):
        nonlocal X, F, G, D, stall
        o = np.argsort(F)[:k]
        X, F, G, D, stall = X[o], F[o], G[o], D[o], stall[o]

    while True:
        it += 1
        frac = ctx.elapsed() / ctx.budget
        if stage == 0 and frac > 0.40:
            cull(256); stage = 1
        if stage == 1 and frac > 0.58:
            cull(128); stage = 2
        if stage == 2 and frac > 0.72:
            stage = 3
            released = True
            dmin[tm] = 2e-6
            dmax[tm] = 2e-5
            D[:, tm] = 1e-5
        if stage == 3 and frac > 0.85:
            cull(64); stage = 4

        Xn = X - np.sign(G) * D * r
        Xn = fix(Xn)
        Fn, Gn = ev(Xn)
        acc = Fn < F
        sg = np.sign(G * Gn)
        Dn = np.where(sg > 0, D * 1.2, np.where(sg < 0, D * 0.5, D))
        Dn = np.where(acc[:, None], Dn, D * 0.5)
        D = np.minimum(np.maximum(Dn, dmin), dmax)
        X = np.where(acc[:, None], Xn, X)
        G = np.where(acc[:, None], Gn, G)
        F = np.where(acc, Fn, F)
        stall = np.where(acc, 0, stall + 1)

        # stall-triggered re-broadening of continuous steps
        st = stall >= 12
        if st.any():
            D[np.ix_(st, nonT)] = 0.01
            stall[st] = 0

        # block crossover (whole components incl. their tunings), frozen phase only
        if (not released) and stage in (1, 2) and it % 30 == 0:
            P = len(X)
            o = np.argsort(F)
            q = P // 4
            top = o[:P // 2]
            worst = o[-q:]
            for w in worst:
                a, b = rng.choice(top, 2, replace=False)
                pick = rng.random(nb) < 0.5
                child = np.where(pick[blk], X[a], X[b])
                mut = (rng.random(dim) < 0.02) & nonT
                child = child + mut * rng.normal(0, 0.05, dim) * r
                X[w] = fix(child[None])[0]
                D[w] = dl0
                D[w, tm] = 0.0
                stall[w] = 0
            fw, gw = ev(X[worst])
            F[worst] = fw
            G[worst] = gw
            ctx.log("it", it, "stage", stage, "best", float(F.min()), "median", float(np.median(F)))

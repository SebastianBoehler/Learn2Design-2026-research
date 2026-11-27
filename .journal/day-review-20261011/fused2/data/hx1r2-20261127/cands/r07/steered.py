import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    span = ub - lb
    tm = np.array([k == "tuning" for k in ctx.kinds], dtype=bool)
    free = ~tm
    names = {}
    comp = np.zeros(dim, dtype=int)
    for i, k in enumerate(ctx.keys):
        c = k.split("|")[0]
        if c not in names:
            names[c] = len(names)
        comp[i] = names[c]
    ncomp = len(names)

    def ev(Z):
        n = Z.shape[0]
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, Z[rng.integers(0, n, pad)]], axis=0)
        f, g = ctx.eval_z(Z)
        f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.asarray(g, dtype=float))
        return f[:n], g[:n]

    def adam_run(X, steps, scale=0.5):
        z = ctx.to_z(X)
        m = np.zeros_like(z)
        v = np.zeros_like(z)
        bf = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 2):
            f, g = ev(z)
            better = f < bf
            bf = np.where(better, f, bf)
            bz[better] = z[better]
            if s == steps + 1:
                break
            g = g.copy()
            g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            z = z - scale * ctx.lr(s, steps) * d
        return np.clip(np.asarray(ctx.to_x(bz), dtype=float), lb, ub), bf

    # ---- initial pool: resonant transplants, ranked by one forward pass
    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all(), dtype=float)), dtype=float)
    X0 = np.clip(X0, lb, ub)
    f0, _ = ev(ctx.to_z(X0))
    order = np.argsort(f0)
    X0 = X0[order]
    f0 = f0[order]
    n0 = len(X0)
    top = min(n0, 256)
    px, pf = adam_run(X0[:top], 60)
    ptr = top  # next unrefined pool entry
    idx = np.argsort(pf)
    P = min(128, top)
    if P < 64:
        P = 64
    sel = idx[:P] if top >= P else np.resize(idx, P)
    popx = px[sel].copy()
    popf = pf[sel].copy()

    best_seen = popf.min()
    stall = 0
    gen = 0
    K = 12
    while True:
        gen += 1
        P = len(popx)
        ranks = np.argsort(np.argsort(popf))

        def tour():
            a = rng.integers(0, P, 2)
            return a[0] if ranks[a[0]] < ranks[a[1]] else a[1]

        child = np.empty_like(popx)
        base = np.empty(P, dtype=int)
        for i in range(P):
            a = i if rng.random() < 0.5 else tour()
            b = tour()
            base[i] = a
            cm = rng.random(ncomp) < rng.choice([0.2, 0.35, 0.5])
            km = cm[comp]
            x = np.where(km, popx[b], popx[a])
            if rng.random() < 0.6:
                r1, r2 = rng.integers(0, P, 2)
                F = rng.uniform(0.3, 0.8)
                cr = rng.uniform(0.1, 0.4)
                msk = (rng.random(dim) < cr) & free
                xn = (x - lb) / span
                dn = (popx[r1] - popx[r2]) / span
                xn = np.where(msk, xn + F * dn, xn)
                x = lb + np.clip(xn, 0.0, 1.0) * span
            child[i] = x
        child = np.clip(child, lb, ub)
        cx, cf = adam_run(child, K)
        imp = cf < popf[base]
        # one-to-one replacement against base parent (process in order of improvement)
        for i in np.argsort(cf):
            if imp[i] and cf[i] < popf[base[i]]:
                popx[base[i]] = cx[i]
                popf[base[i]] = cf[i]

        # elite polishing
        if gen % 5 == 0:
            e = np.argsort(popf)[:64]
            ex, ef = adam_run(popx[e], 40)
            ok = ef < popf[e]
            popx[e[ok]] = ex[ok]
            popf[e[ok]] = ef[ok]

        cur = popf.min()
        if cur < best_seen - 1e-3:
            best_seen = cur
            stall = 0
        else:
            stall += 1
        if stall >= 4 and ptr < n0:
            # broaden: inject fresh unrefined transplants over the worst members
            k = min(32, n0 - ptr, P)
            nx, nf = adam_run(X0[ptr:ptr + k], 40)
            ptr += k
            worst = np.argsort(-popf)[:k]
            popx[worst] = nx
            popf[worst] = nf
            stall = 0
        ctx.log("gen", gen, "best", float(popf.min()), "med", float(np.median(popf)))

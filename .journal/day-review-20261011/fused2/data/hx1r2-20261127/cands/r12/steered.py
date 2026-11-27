import numpy as np

def search(ctx):
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    S = 0.02
    rng = ctx.rng
    budget = float(ctx.budget)
    comps = [k.split("|")[0] for k in ctx.keys]
    uc = sorted(set(comps))
    cidx = np.array([uc.index(c) for c in comps])

    def sig(z):
        return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))

    def make(X):
        X = np.asarray(X, float)
        Xs = np.asarray(ctx.resonate(X))
        A = Xs.copy()
        atlb = np.abs(A - lb) < 1e-6
        atub = np.abs(ub - A) < 1e-6
        B = (atlb | atub) & tm[None, :]
        I = np.where(atub, -1.0, 1.0)
        W = np.zeros_like(X)
        Xc = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
        Z = np.nan_to_num(np.asarray(ctx.to_z(Xc)), posinf=20, neginf=-20)
        W = np.where(tm[None, :], np.where(B, 0.7, 0.0), Z)
        return {"A": A, "I": I, "B": B, "W": W}

    def toX(st):
        W = st["W"]
        Xn = lb + span * sig(W)
        off = np.where(st["B"], S * (W * W + 0.01), S * W)
        xt = np.clip(st["A"] + st["I"] * off, lb + 1e-4, ub - 1e-4)
        return np.where(tm[None, :], xt, Xn), off

    def evalst(st):
        X, _ = toX(st)
        n = X.shape[0]
        pad = (-n) % 64
        if pad:
            X = np.concatenate([X, np.repeat(X[:1], pad, 0)], 0)
        fs, gs = [], []
        for i in range(0, X.shape[0], 512):
            f, g = ctx.eval_x(X[i:i + 512])
            fs.append(np.asarray(f)); gs.append(np.asarray(g))
        f = np.concatenate(fs)[:n]
        gz = np.concatenate(gs)[:n]
        Xn = X[:n]
        W = st["W"]
        dxdz = (Xn - lb) * (ub - Xn) / span
        dxdu = st["I"] * np.where(st["B"], 2 * S * W, S)
        g = np.where(tm[None, :], gz / np.maximum(dxdz, 1e-9) * dxdu, gz)
        g = np.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
        f = np.nan_to_num(f, nan=1e6, posinf=1e6)
        return f, g

    def sel(st, idx):
        return {k: v[idx].copy() for k, v in st.items()}

    def cat(a, b):
        return {k: np.concatenate([a[k], b[k]], 0) for k in a}

    def run(st, deadline, lr0, lr1):
        n = st["W"].shape[0]
        m = np.zeros((n, dim)); v = np.zeros((n, dim))
        bestW = st["W"].copy(); bestf = np.full(n, np.inf)
        t = 0; start = ctx.elapsed()
        while True:
            t += 1
            f, g = evalst(st)
            imp = f < bestf
            bestW[imp] = st["W"][imp]; bestf = np.where(imp, f, bestf)
            now = ctx.elapsed()
            if now >= deadline:
                break
            frac = min(1.0, (now - start) / max(deadline - start, 1e-6))
            lr = lr0 + (lr1 - lr0) * frac
            m, v, d = ctx.adam(m, v, g, t)
            st["W"] = st["W"] - lr * np.asarray(d)
        out = dict(st); out["W"] = bestW
        return out, bestf

    # Stage 1: score every snapped transplant, no steps
    X0 = np.asarray(ctx.transplant_all())
    st0 = make(X0)
    f0, _ = evalst(st0)
    try:
        tops = [e["topology"] for e in ctx.library]
        if len(tops) != len(f0):
            tops = [str(i) for i in range(len(f0))]
    except Exception:
        tops = [str(i) for i in range(len(f0))]
    order = np.argsort(f0)
    K = 256
    cnt = {}
    chosen = []
    for i in order:
        c = cnt.get(tops[i], 0)
        if c < 6:
            chosen.append(i); cnt[tops[i]] = c + 1
        if len(chosen) >= K:
            break
    for i in order:
        if len(chosen) >= K:
            break
        if i not in chosen:
            chosen.append(i)
    chosen = np.array(chosen[:K])
    if len(chosen) < K:
        chosen = np.resize(chosen, K)
    pop = sel(st0, chosen)
    ctx.log("stage1 best", float(np.min(f0)), "median chosen", float(np.median(f0[chosen])))

    # Stage 2: refine donors in offset chart
    pop, fp = run(pop, 0.50 * budget, 0.2, 0.06)
    ctx.log("stage2 best", float(np.min(fp)))

    # Stage 3: lock-coherent component crossover
    o = np.argsort(fp)
    top = sel(pop, o[:48])
    nT = 48
    NC = 256
    ia = rng.integers(0, nT, NC)
    ib = rng.integers(0, nT, NC)
    cm = rng.random((NC, len(uc))) < 0.4
    colmask = cm[:, cidx]
    child = {}
    for k in top:
        a = top[k][ia]; b = top[k][ib]
        child[k] = np.where(colmask, b, a)
    child, fc = run(child, 0.72 * budget, 0.15, 0.05)
    ctx.log("stage3 best", float(np.min(fc)))

    # Stage 4: long refinement of best 64 from the union
    allp = cat(pop, child)
    fall = np.concatenate([fp, fc])
    o = np.argsort(fall)[:64]
    fin = sel(allp, o)
    while True:
        fin, ff = run(fin, budget, 0.08, 0.01)
        ctx.log("final best", float(np.min(ff)))

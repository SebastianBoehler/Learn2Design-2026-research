import numpy as np

def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    rngw = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    kinds = list(ctx.kinds)

    lib = ctx.library
    T = np.asarray(ctx.transplant_all(), float)
    losses = np.array([e["loss"] for e in lib], float)
    n = min(len(T), len(losses))
    T = T[:n]
    losses = losses[:n]
    order = np.argsort(losses)
    T = T[order]

    # component groups
    comp_names = [k.split("|")[0] for k in ctx.keys]
    uniq = sorted(set(comp_names))
    groups = [np.array([i for i, c in enumerate(comp_names) if c == u]) for u in uniq]

    def snap(X, frac=0.08):
        X = X.copy()
        lo = lb + frac * rngw
        hi = ub - frac * rngw
        nt = ~tm
        for j in range(dim):
            if nt[j] and kinds[j] != "power":
                c = X[:, j]
                c[c < lo[j]] = lb[j]
                c[c > hi[j]] = ub[j]
                X[:, j] = c
        return X

    top = T[: max(8, n // 2)]
    starts = [T]
    target = 1536
    need = target - len(T)
    kids = []
    while len(kids) < max(need, 0):
        a = top[rng.integers(len(top))]
        b = top[rng.integers(len(top))]
        c = a.copy()
        pick = rng.random(len(groups)) < 0.5
        for g, p in zip(groups, pick):
            if p:
                c[g] = b[g]
        kids.append(c)
    if kids:
        K = np.array(kids)
        # half of children are sharpened toward bounds
        h = len(K) // 2
        K[:h] = snap(K[:h])
        starts.append(K)
    X = np.vstack(starts)
    X = np.asarray(ctx.resonate(X))
    m = (len(X) // 64) * 64
    X = X[rng.permutation(len(X))[:m]] if m >= 64 else X

    Z = np.asarray(ctx.to_z(X), float)
    Z = np.clip(Z, -9.0, 9.0)
    Z[:, tm] = np.where(X[:, tm] >= (lb + ub)[tm] / 2, 14.0, -14.0)

    def pad(Z):
        r = (-len(Z)) % 64
        if r:
            Z = np.vstack([Z, Z[:r]])
        return Z

    def run(Zs, steps, fn, lr0, lr1):
        Zs = pad(Zs.copy())
        mm = np.zeros_like(Zs)
        vv = np.zeros_like(Zs)
        f = None
        for s in range(1, steps + 1):
            f, g = fn(Zs)
            g = np.asarray(g)
            g = np.nan_to_num(g)
            g[:, tm] = 0.0
            mm, vv, d = ctx.adam(mm, vv, g, s)
            lr = lr0 + (lr1 - lr0) * (s / steps)
            Zs = Zs - lr * np.asarray(d)
            Zs[:, tm] = Z0t[None, :] if False else Zs[:, tm]
        f, _ = fn(Zs)
        return Zs, np.asarray(f)

    Z0t = None

    # stage 1: low fidelity screen
    fn_lo = None
    try:
        ctx.eval_z_lowfi(Z[:64], 10)
        fn_lo = lambda z: ctx.eval_z_lowfi(z, 10)
    except Exception:
        fn_lo = ctx.eval_z
    Zs, f = run(Z, 40, fn_lo, 0.2, 0.1)
    idx = np.argsort(f)[: min(256, len(f))]
    Zc = Zs[idx]
    ctx.log("screen done", ctx.elapsed(), float(np.min(f)))

    # stage 2: full fidelity halving
    Zc, f = run(Zc, 100, ctx.eval_z, 0.15, 0.08)
    idx = np.argsort(f)[:64]
    Zc = Zc[idx]
    ctx.log("stage2", ctx.elapsed(), float(np.min(f)))

    # stage 3: remaining time on top 64 with time-based lr decay
    mm = np.zeros_like(Zc)
    vv = np.zeros_like(Zc)
    s = 0
    t0 = ctx.elapsed()
    tot = max(ctx.remaining(), 1.0)
    while True:
        s += 1
        f, g = ctx.eval_z(Zc)
        g = np.nan_to_num(np.asarray(g))
        g[:, tm] = 0.0
        mm, vv, d = ctx.adam(mm, vv, g, s)
        frac = min(1.0, (ctx.elapsed() - t0) / tot)
        lr = 0.08 - 0.06 * frac
        Zc = Zc - lr * np.asarray(d)

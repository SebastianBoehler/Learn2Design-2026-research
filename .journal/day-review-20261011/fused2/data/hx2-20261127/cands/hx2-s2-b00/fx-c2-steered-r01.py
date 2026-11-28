import numpy as np

def search(ctx):
    tm = np.asarray(ctx.tuning_mask).astype(bool)
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    rng = ctx.rng
    dim = ctx.dim
    span = ub - lb
    eps = 1e-3

    def snap(X):
        X = np.array(X, dtype=float)
        c = np.round(X[:, tm] / 180.0) * 180.0
        c = np.clip(c, lb[tm] + eps, ub[tm] - eps)
        X[:, tm] = c
        return X

    def pad(X):
        n = X.shape[0]
        m = (-n) % 64
        if m:
            X = np.concatenate([X, X[rng.integers(0, n, m)]], axis=0)
        return X

    def safe_z(X):
        Xc = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
        return np.clip(np.asarray(ctx.to_z(Xc), dtype=float), -12, 12)

    def build(Z, C, D):
        X = np.array(ctx.to_x(Z), dtype=float)
        X[:, tm] = np.clip(C + D, lb[tm] + eps, ub[tm] - eps)
        return X

    def evalx(X):
        f, g = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e6, posinf=1e6)
        g = np.nan_to_num(np.asarray(g, dtype=float))
        return f, g

    def stage(X0, frac_time, tend_abs, lr0=0.2):
        # X0: rows (multiple of 64) already snapped. Returns best X per row and merits.
        n = X0.shape[0]
        Z = safe_z(X0)
        C = X0[:, tm].copy()
        D = np.zeros_like(C)
        m = np.zeros_like(Z); v = np.zeros_like(Z)
        bestM = np.full(n, np.inf); bestX = X0.copy()
        t0 = ctx.elapsed()
        T = max(tend_abs - t0, 1e-3)
        s = 0
        while True:
            now = ctx.elapsed()
            if now >= tend_abs:
                break
            p = min((now - t0) / T, 1.0)
            X = build(Z, C, D)
            f, g = evalx(X)
            imp = f < bestM
            bestM[imp] = f[imp]; bestX[imp] = X[imp]
            s += 1
            # tuning gradient in degrees
            sx = np.clip((X[:, tm] - lb[tm]) / span[tm], 1e-7, 1 - 1e-7)
            dxdz = span[tm] * sx * (1 - sx)
            gt = g[:, tm] / dxdz
            gg = g.copy()
            gg[:, tm] = gt
            m, v, d = ctx.adam(m, v, gg, s)
            d = np.asarray(d, dtype=float)
            lr = lr0 * (1 - 0.9 * p)
            Znew = Z - lr * d
            Znew[:, tm] = Z[:, tm]
            Z = np.clip(Znew, -12, 12)
            lrdeg = 0.03 * (1 - p) + 0.002
            D = np.clip(D - lrdeg * d[:, tm], -0.5, 0.5)
            # re-impose lock periodically
            if s % 20 == 0 and ctx.elapsed() < tend_abs:
                Xs = build(Z, C, np.zeros_like(D))
                fs, _ = evalx(Xs)
                reset = fs < f
                D[reset] = 0.0
                imp = fs < bestM
                bestM[imp] = fs[imp]; bestX[imp] = Xs[imp]
        return bestX, bestM

    Xall = ctx.transplant_all()
    Xall = np.asarray(Xall, dtype=float)
    if Xall.shape[0] < 256:
        Xr = np.asarray(ctx.resonate(Xall), dtype=float)
        Xall = np.concatenate([Xall, Xr], axis=0)
    X0 = pad(snap(Xall))

    margin = 15.0
    t_start = ctx.elapsed()
    avail = max(ctx.budget - t_start - margin, 60.0)
    t_end = t_start + avail
    t1 = t_start + 0.30 * avail
    t2 = t_start + 0.60 * avail

    # stage 1: everything
    Xb, Mb = stage(X0, 0.3, t1)
    ord_ = np.argsort(Mb)
    k = max(64, (len(ord_) // 4 // 64) * 64)
    Xk = Xb[ord_[:k]]
    ctx.log("stage1 best", float(Mb[ord_[0]]), "n", len(ord_))

    # stage 2: top quarter
    Xb, Mb = stage(Xk, 0.3, t2, lr0=0.12)
    ord_ = np.argsort(Mb)
    ctx.log("stage2 best", float(Mb[ord_[0]]))

    # stage 3: top 32 parents + 32 mutants with +-180 shifted tunings
    par = Xb[ord_[:32]]
    nt = int(tm.sum())
    mut = par.copy()
    for i in range(32):
        sel = rng.random(nt) < 0.03
        sh = rng.choice([-180.0, 180.0], size=nt)
        c = mut[i, tm].copy()
        c[sel] = c[sel] + sh[sel]
        mut[i, tm] = np.clip(c, lb[tm] + eps, ub[tm] - eps)
    X3 = np.concatenate([par, mut], axis=0)
    # keep the best-found parents fixed in lock but allow offsets
    Xb, Mb = stage(X3, 0.4, t_end, lr0=0.06)
    ctx.log("stage3 best", float(np.min(Mb)))

    # leftover: polish best row batch until the budget ends
    ord_ = np.argsort(Mb)
    Xp = pad(Xb[ord_[:16]])
    while True:
        Xp, _ = stage(Xp, 1.0, ctx.elapsed() + 30.0, lr0=0.03)

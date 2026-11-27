import numpy as np
import time


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    eps = 1e-6 * (ub - lb)
    rng = ctx.rng
    rngw = np.maximum(ub - lb, 1e-12)

    def ev(z):
        n = z.shape[0]
        p = (-n) % 64
        zz = np.vstack([z, np.repeat(z[-1:], p, axis=0)]) if p else z
        f, g = ctx.eval_z(zz)
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f[:n], g[:n]

    def to_z(X):
        return np.asarray(ctx.to_z(np.clip(X, lb + eps, ub - eps)), float)

    def to_x(Z):
        return np.asarray(ctx.to_x(Z), float)

    X = np.asarray(ctx.transplant_all(), float)
    n_all = len(X)
    sel = np.arange(n_all)
    try:
        lib = ctx.library
        if len(lib) == n_all:
            dl = np.array([float(e["loss"]) for e in lib])
            order = np.argsort(dl)
            top = order[:512]
            rest = order[512:]
            if len(rest) > 0:
                extra = rng.choice(rest, size=min(128, len(rest)), replace=False)
                sel = np.concatenate([top, extra])
            else:
                sel = top
    except Exception:
        sel = np.arange(n_all)
    X = X[sel]
    Z = to_z(X)
    N = len(Z)

    ev(Z[:64])
    t0 = time.time()
    ev(Z[:64])
    brate = 0.85 / max(time.time() - t0, 1e-3)

    sc = np.ones(Z.shape[1])
    sc[tm] = 0.10
    tscale = sc

    def pick(bz, bf, rows):
        n = len(bz)
        if n <= rows:
            return np.arange(n)
        U = (to_x(bz) - lb) / rngw
        sq = (U ** 2).sum(1)
        D2 = sq[:, None] + sq[None, :] - 2.0 * U @ U.T
        D = np.sqrt(np.maximum(D2, 0.0)) / np.sqrt(U.shape[1])
        np.fill_diagonal(D, np.inf)
        nn = D.min(1)
        thr = 0.5 * float(np.median(nn))
        od = np.argsort(bf)
        acc = []
        for i in od:
            if len(acc) >= rows:
                break
            if not acc or D[i, acc].min() > thr:
                acc.append(int(i))
        if len(acc) < rows:
            have = set(acc)
            for i in od:
                if len(acc) >= rows:
                    break
                if int(i) not in have:
                    acc.append(int(i))
        return np.array(acc[:rows])

    def snap(Z, f_cur):
        Xs = to_x(Z)
        t = Xs[:, tm]
        r = np.round(t / 180.0) * 180.0
        near = np.abs(t - r) < 5.0
        Xs[:, tm] = np.clip(np.where(near, r, t), lb[tm], ub[tm])
        Zs = to_z(Xs)
        fs, _ = ev(Zs)
        better = fs < f_cur
        Zn = Z.copy()
        Zn[better] = Zs[better]
        fn = np.where(better, fs, f_cur)
        Xb = to_x(Zn)
        frac = (Xb - lb) / rngw
        lo = (frac < 0.03) & (~tm)
        hi = (frac > 0.97) & (~tm)
        Xb = np.where(lo, lb, np.where(hi, ub, Xb))
        Zb = to_z(Xb)
        fb, _ = ev(Zb)
        better = fb < fn
        Zn[better] = Zb[better]
        fn = np.where(better, fb, fn)
        return Zn, fn

    def nb(n):
        return (n + 63) // 64

    T = max(ctx.remaining() - 15.0, 60.0)
    ladder = [(N, 22), (384, 20), (256, 22), (128, 60)]
    ladder = [(min(r, N), s) for r, s in ladder]
    base_cost = sum(nb(r) * s for r, s in ladder)
    scale = min(3.5, 0.62 * T * brate / max(base_cost, 1))
    rungs = [(r, max(5, int(s * scale))) for r, s in ladder]
    S = sum(s for _, s in rungs)
    lr_hi, lr_lo = 0.3, 0.03

    def lr_at(s):
        return lr_hi * (lr_lo / lr_hi) ** (min(s, S) / float(S))

    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    bz = Z.copy()
    bf = np.full(len(Z), np.inf)
    s = 0
    for ri, (rows, nsteps) in enumerate(rungs):
        if len(Z) > rows:
            keep = pick(bz, bf, rows)
            Z, m, v, bz, bf = Z[keep], m[keep], v[keep], bz[keep], bf[keep]
        for _ in range(nsteps):
            s += 1
            f, g = ev(Z)
            imp = f < bf
            bf = np.where(imp, f, bf)
            bz[imp] = Z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            Z = Z - lr_at(s) * d * tscale
    f, _ = ev(Z)
    imp = f < bf
    bf = np.where(imp, f, bf)
    bz[imp] = Z[imp]
    keep = pick(bz, bf, 64)
    Zc = bz[keep].copy()
    fc0 = bf[keep].copy()
    Zc, fc0 = snap(Zc, fc0)

    # batched per-row L-BFGS with parallel step-length search
    n = len(Zc)
    dim = Zc.shape[1]
    M = 10
    alphas = [0.1, 0.3, 1.0, 3.0]
    fc, gc = ev(Zc)
    Slist, Ylist, Vlist = [], [], []
    step0 = np.full(n, 0.1)
    it = 0
    while True:
        it += 1
        q = gc * sc
        K = len(Slist)
        a_list = [None] * K
        for i in range(K - 1, -1, -1):
            Si, Yi, Vi = Slist[i], Ylist[i], Vlist[i]
            sy = np.sum(Si * Yi, axis=1)
            rho = np.where(Vi, 1.0 / np.where(Vi, np.maximum(sy, 1e-30), 1.0), 0.0)
            a = rho * np.sum(Si * q, axis=1)
            a_list[i] = (a, rho)
            q = q - a[:, None] * Yi
        gamma = np.ones(n)
        has_hist = np.zeros(n, bool)
        for i in range(K - 1, -1, -1):
            Vi = Vlist[i]
            take = Vi & (~has_hist)
            if take.any():
                sy = np.sum(Slist[i] * Ylist[i], axis=1)
                yy = np.sum(Ylist[i] * Ylist[i], axis=1)
                gamma = np.where(take, sy / np.maximum(yy, 1e-30), gamma)
                has_hist |= take
        r = q * gamma[:, None]
        for i in range(K):
            Yi, Si = Ylist[i], Slist[i]
            a, rho = a_list[i]
            b = rho * np.sum(Yi * r, axis=1)
            r = r + Si * (a - b)[:, None]
        p = -r
        g0 = gc * sc
        p0 = -g0 / (np.max(np.abs(g0), axis=1, keepdims=True) + 1e-30) * step0[:, None]
        p = np.where(has_hist[:, None], p, p0)
        cands = [Zc + al * (sc * p) for al in alphas]
        ZC = np.vstack(cands)
        fC, gC = ev(ZC)
        nk = len(cands)
        fK = fC.reshape(nk, n)
        kb = np.argmin(fK, axis=0)
        ar = np.arange(n)
        fbest = fK[kb, ar]
        imp = fbest < fc - 1e-12
        idx = kb * n + ar
        Znew = Zc.copy()
        gnew = gc.copy()
        Znew[imp] = ZC[idx[imp]]
        gnew[imp] = gC[idx[imp]]
        s_vec = np.zeros_like(Zc)
        y_vec = np.zeros_like(Zc)
        s_vec[imp] = (Znew[imp] - Zc[imp]) / sc
        y_vec[imp] = (gnew[imp] - gc[imp]) * sc
        sy = np.sum(s_vec * y_vec, axis=1)
        good = imp & (sy > 1e-12)
        # failed rows: drop their history, shrink first step
        fail = ~imp
        for i in range(len(Vlist)):
            Vlist[i] = Vlist[i] & (~fail)
        step0 = np.where(fail, np.maximum(step0 * 0.3, 1e-4),
                         np.minimum(step0 * 1.5, 0.3))
        Slist.append(s_vec)
        Ylist.append(y_vec)
        Vlist.append(good)
        if len(Slist) > M:
            Slist.pop(0)
            Ylist.pop(0)
            Vlist.pop(0)
        Zc, gc = Znew, gnew
        fc = np.where(imp, fbest, fc)
        if it % 40 == 0:
            Zs, fs = snap(Zc, fc)
            ch = fs < fc
            if ch.any():
                Zc[ch] = Zs[ch]
                fc = np.where(ch, fs, fc)
                f2, g2 = ev(Zc)
                gc = g2
                for i in range(len(Vlist)):
                    Vlist[i] = Vlist[i] & (~ch)

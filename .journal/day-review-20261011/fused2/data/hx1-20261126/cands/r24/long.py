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

    tscale = np.ones(Z.shape[1])
    tscale[tm] = 0.10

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
    ladder = [(N, 25), (384, 30), (256, 30), (128, 60), (64, 150)]
    ladder = [(min(r, N), s) for r, s in ladder]
    base_cost = sum(nb(r) * s for r, s in ladder)
    scale = min(3.0, 0.86 * T * brate / max(base_cost, 1))
    rungs = [(r, max(5, int(s * scale))) for r, s in ladder]
    S = sum(s for _, s in rungs)
    lr_hi, lr_lo = 0.3, 0.01

    def lr_at(s):
        return lr_hi * (lr_lo / lr_hi) ** (min(s, S) / float(S))

    def tol_at(s):
        return 0.03 * max(0.0, 1.0 - min(s, S) / float(S))

    # accepted state
    Zc = Z.copy()
    fc, gc = ev(Zc)
    n0 = len(Zc)
    m = np.zeros_like(Zc)
    v = np.zeros_like(Zc)
    lrm = np.ones(n0)
    bz = Zc.copy()
    bf = fc.copy()
    s = 0

    def step(Zc, fc, gc, m, v, lrm, bz, bf, s, lr_base, tol):
        m2, v2, d = ctx.adam(m, v, gc, s)
        Zn = Zc - (lr_base * lrm)[:, None] * d * tscale
        fn, gn = ev(Zn)
        tolr = np.where(fc < 1000.0, tol, 0.0)
        acc = fn <= fc + tolr
        Zc = np.where(acc[:, None], Zn, Zc)
        gc = np.where(acc[:, None], gn, gc)
        fc = np.where(acc, fn, fc)
        m = np.where(acc[:, None], m2, m)
        v = np.where(acc[:, None], v2, v)
        lrm = np.where(acc, np.minimum(lrm * 1.15, 3.0),
                       np.maximum(lrm * 0.5, 0.02))
        imp = fc < bf
        bf = np.where(imp, fc, bf)
        bz[imp] = Zc[imp]
        return Zc, fc, gc, m, v, lrm, bz, bf

    for ri, (rows, nsteps) in enumerate(rungs):
        if len(Zc) > rows:
            keep = pick(bz, bf, rows)
            Zc, fc, gc = Zc[keep], fc[keep], gc[keep]
            m, v, lrm = m[keep], v[keep], lrm[keep]
            bz, bf = bz[keep], bf[keep]
        for _ in range(nsteps):
            s += 1
            Zc, fc, gc, m, v, lrm, bz, bf = step(
                Zc, fc, gc, m, v, lrm, bz, bf, s, lr_at(s), tol_at(s))

    Z = bz.copy()
    Z, f = snap(Z, bf.copy())
    bz, bf = Z.copy(), f.copy()
    Zc = bz.copy()
    fc, gc = ev(Zc)
    m = np.zeros_like(Zc)
    v = np.zeros_like(Zc)
    lrm = np.ones(len(Zc))
    t = 0
    while True:
        t += 1
        Zc, fc, gc, m, v, lrm, bz, bf = step(
            Zc, fc, gc, m, v, lrm, bz, bf, t, 0.01, 0.0)
        if t % 150 == 0:
            Zs, fs = snap(bz, bf)
            ch = fs < bf
            if ch.any():
                bz[ch] = Zs[ch]
                bf = np.where(ch, fs, bf)
                Zc[ch] = Zs[ch]
                fc2, gc2 = ev(Zc)
                fc, gc = fc2, gc2
                m[ch] = 0.0
                v[ch] = 0.0

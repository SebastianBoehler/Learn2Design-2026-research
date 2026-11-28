import numpy as np
import time


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)
    eps = 1e-6 * (ub - lb)
    rng = ctx.rng
    rngw = np.maximum(ub - lb, 1e-12)

    def clean(f, g):
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    def padz(z):
        n = z.shape[0]
        p = (-n) % 64
        zz = np.vstack([z, np.repeat(z[-1:], p, axis=0)]) if p else z
        return zz, n

    def ev(z):
        zz, n = padz(z)
        f, g = ctx.eval_z(zz)
        f, g = clean(f, g)
        return f[:n], g[:n]

    def ev_lo(z):
        zz, n = padz(z)
        f, g = ctx.eval_z_lowfi(zz, 10)
        f, g = clean(f, g)
        return f[:n], g[:n]

    def to_z(X):
        return np.asarray(ctx.to_z(np.clip(X, lb + eps, ub - eps)), float)

    def to_x(Z):
        return np.asarray(ctx.to_x(Z), float)

    X = np.asarray(ctx.transplant_all(), float)
    n_all = len(X)
    order = np.arange(n_all)
    try:
        lib = ctx.library
        if len(lib) == n_all:
            dl = np.array([float(e["loss"]) for e in lib])
            order = np.argsort(dl)
    except Exception:
        order = np.arange(n_all)

    tscale = np.ones(len(lb))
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
        Zb2 = to_z(Xb)
        fb, _ = ev(Zb2)
        better = fb < fn
        Zn[better] = Zb2[better]
        fn = np.where(better, fb, fn)
        return Zn, fn

    def nb(n):
        return (n + 63) // 64

    # full-fidelity warm-up (compile) and throughput
    Zfull = to_z(X[order[:640]])
    ev(Zfull[:64])
    t0 = time.time()
    ev(Zfull[:64])
    brate = 0.85 / max(time.time() - t0, 1e-3)

    pool_ok = False
    Z = Zfull
    try:
        Zlo = to_z(X[order[:1024]])
        NL = len(Zlo)
        ev_lo(Zlo[:64])  # builds + compiles the second engine
        t0 = time.time()
        ev_lo(Zlo[:64])
        lrate = 0.85 / max(time.time() - t0, 1e-3)
        budget = 0.15 * max(ctx.remaining() - 15.0, 60.0)
        steps = int(max(15, min(60, budget * lrate / nb(NL))))
        m = np.zeros_like(Zlo)
        v = np.zeros_like(Zlo)
        bz = Zlo.copy()
        bf = np.full(NL, np.inf)
        Zc = Zlo.copy()
        for st in range(1, steps + 1):
            f, g = ev_lo(Zc)
            imp = f < bf
            bf = np.where(imp, f, bf)
            bz[imp] = Zc[imp]
            m, v, d = ctx.adam(m, v, g, st)
            lr = 0.3 * (0.05 / 0.3) ** (st / float(steps))
            Zc = Zc - lr * d * tscale
        keep = pick(bz, bf, 384)
        Z = bz[keep]
        pool_ok = True
    except Exception:
        Z = Zfull
        pool_ok = False
    N = len(Z)

    T = max(ctx.remaining() - 15.0, 60.0)
    if pool_ok:
        ladder = [(N, 40), (256, 30), (128, 60), (64, 150)]
        lr_hi = 0.2
    else:
        ladder = [(N, 25), (384, 30), (256, 30), (128, 60), (64, 150)]
        lr_hi = 0.3
    ladder = [(min(r, N), s) for r, s in ladder]
    base_cost = sum(nb(r) * s for r, s in ladder)
    scale = min(3.0, 0.86 * T * brate / max(base_cost, 1))
    rungs = [(r, max(5, int(s * scale))) for r, s in ladder]
    S = sum(s for _, s in rungs)
    lr_lo = 0.01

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
    Z = bz.copy()
    Z, f = snap(Z, bf.copy())
    bz, bf = Z.copy(), f.copy()
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    t = 0
    while True:
        t += 1
        f, g = ev(Z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = Z[imp]
        m, v, d = ctx.adam(m, v, g, t)
        Z = Z - 0.01 * d * tscale
        bad = f > bf + 0.1
        if bad.any():
            Z[bad] = bz[bad]
            m[bad] = 0.0
            v[bad] = 0.0
        if t % 150 == 0:
            Zs, fs = snap(bz, bf)
            ch = fs < bf
            if ch.any():
                bz[ch] = Zs[ch]
                bf = np.where(ch, fs, bf)
                Z[ch] = Zs[ch]
                m[ch] = 0.0
                v[ch] = 0.0

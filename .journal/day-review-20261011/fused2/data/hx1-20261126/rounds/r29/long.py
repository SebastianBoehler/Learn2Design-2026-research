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
    order = np.arange(n_all)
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
    ladder = [(N, 25), (384, 22), (256, 25), (128, 55), (64, 200)]
    ladder = [(min(r, N), s) for r, s in ladder]
    base_cost = sum(nb(r) * s for r, s in ladder)
    scale = min(3.5, 0.95 * T * brate / max(base_cost, 1))
    rungs = [(r, max(5, int(s * scale))) for r, s in ladder]
    S = sum(s for _, s in rungs)
    lr_hi, lr_lo = 0.3, 0.01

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

    # diagnostic line: formats of topology, keys, roles, donor overlap
    try:
        keys = list(ctx.keys)
        kinds = list(ctx.kinds)
        roles = list(ctx.roles)
        idx = np.linspace(0, len(keys) - 1, 8).astype(int)
        samp = ";".join("%s:%s:%s" % (keys[i], kinds[i], roles[i]) for i in idx)
        uniq = len(set(str(r) for r in roles if r is not None))
        nnone = sum(1 for r in roles if r is None)
        lib = ctx.library
        ov = []
        for e in lib[:200]:
            kv = e["kv"]
            ov.append(np.mean([k in kv for k in keys]))
        top_e = lib[int(order[0])]
        ov_top = float(np.mean([k in top_e["kv"] for k in keys]))
        dkeys = list(top_e["kv"].keys())[:4]
        msg = ("TOPO[%s] SAMPLE[%s] uniqroles=%d none=%d dim=%d overlap_mean=%.3f "
               "overlap_top=%.3f donorTOPO[%s] donorkeys%s best=%.4f"
               % (str(ctx.topology)[:220], samp, uniq, nnone, len(keys),
                  float(np.mean(ov)), ov_top, str(top_e["topology"])[:160],
                  dkeys, float(bf.min())))
        ctx.log(msg.replace("\n", " "))
    except Exception as ex:
        ctx.log("diag failed %s" % str(ex)[:100])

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

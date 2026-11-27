import numpy as np
import time
import re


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

    Xall = np.asarray(ctx.transplant_all(), float)
    n_all = len(Xall)
    order = np.arange(n_all)
    have_loss = False
    try:
        lib = ctx.library
        if len(lib) == n_all:
            dl = np.array([float(e["loss"]) for e in lib])
            order = np.argsort(dl)
            have_loss = True
    except Exception:
        order = np.arange(n_all)
        lib = None

    # ---------- role-aware variants ----------
    diag = "role: skipped"
    variants = None
    try:
        keys = [str(k) for k in ctx.keys]
        roles = [str(r) for r in ctx.roles]
        bn = sorted(set(re.findall(r"boundary(\d\d)", " ".join(keys))))
        orders = [bn]
        top_ = ["0%d" % c for c in (1, 2, 3)]
        right_ = ["%d4" % r for r in (1, 2, 3)]
        bot_ = ["4%d" % c for c in (1, 2, 3)]
        left_ = ["%d0" % r for r in (1, 2, 3)]
        if set(top_ + right_ + bot_ + left_) == set(bn):
            orders.append(top_ + right_ + bot_ + left_)
            orders.append(top_ + right_ + bot_[::-1] + left_[::-1])
        pat = re.compile(r"(?<!\d)(\d)(\d)(?!\d)")

        def make_sig(topo, rowmajor, ordr):
            parts = str(topo).split("-")
            cells, ports = parts[0], parts[1]

            def repl(mo):
                d1, d2 = mo.group(1), mo.group(2)
                if d1 in "04" or d2 in "04":
                    nm = d1 + d2
                    lt = ports[ordr.index(nm)] if nm in ordr else "?"
                    return "<" + lt + ">"
                if rowmajor:
                    idx = (int(d1) - 1) * 3 + (int(d2) - 1)
                else:
                    idx = (int(d2) - 1) * 3 + (int(d1) - 1)
                return "[" + cells[idx] + "]"

            return lambda key: pat.sub(repl, key)

        nk = len(keys)
        pi = rng.integers(0, nk, size=6000)
        pj = rng.integers(0, nk, size=6000)
        okp = pi != pj
        pi, pj = pi[okp], pj[okp]
        req = np.array([roles[a] == roles[b] for a, b in zip(pi, pj)])
        best = None
        for rm in (True, False):
            for oi, ordr in enumerate(orders):
                try:
                    fn = make_sig(ctx.topology, rm, ordr)
                    sg = [fn(k) for k in keys]
                except Exception:
                    continue
                seq = np.array([sg[a] == sg[b] for a, b in zip(pi, pj)])
                prec = (req[seq].mean() if seq.any() else 0.0)
                rec = (seq[req].mean() if req.any() else 0.0)
                sc = prec + rec
                if best is None or sc > best[0]:
                    best = (sc, rm, oi, prec, rec, sg)
        sc, rm, oi, prec, rec, sigT = best
        diag = "role: rm=%s ord=%d prec=%.3f rec=%.3f" % (rm, oi, prec, rec)
        if prec >= 0.95 and have_loss:
            ordr = orders[oi]
            fn_d = {}
            variants = []
            for idx in order[:128]:
                e = lib[int(idx)]
                kv = e["kv"]
                fn = make_sig(e["topology"], rm, ordr)
                dmap = {}
                for kd in kv.keys():
                    try:
                        dmap.setdefault(fn(str(kd)), []).append(kd)
                    except Exception:
                        pass
                row = Xall[int(idx)].copy()
                kvs = {str(a): b for a, b in kv.items()}
                for i, k in enumerate(keys):
                    cand = dmap.get(sigT[i])
                    if not cand:
                        continue
                    kd = k if k in kvs else cand[0]
                    val = kvs.get(str(kd))
                    if val is None:
                        continue
                    try:
                        row[i] = float(np.clip(float(val), lb[i], ub[i]))
                    except Exception:
                        pass
                variants.append(row)
            variants = np.array(variants)
    except Exception as ex:
        variants = None
        diag = "role failed %s" % str(ex)[:80]

    # ---------- pool ----------
    top = order[:512]
    rest = order[512:]
    if variants is not None and len(variants) > 0:
        Xp = np.vstack([Xall[top], variants])
        origin = np.concatenate([np.zeros(len(top), int),
                                 np.ones(len(variants), int)])
    else:
        if len(rest) > 0:
            extra = rng.choice(rest, size=min(128, len(rest)), replace=False)
            sel = np.concatenate([top, extra])
        else:
            sel = top
        Xp = Xall[sel]
        origin = np.zeros(len(sel), int)
    Z = to_z(Xp)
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
    org_hist = []
    for ri, (rows, nsteps) in enumerate(rungs):
        if len(Z) > rows:
            keep = pick(bz, bf, rows)
            Z, m, v, bz, bf = Z[keep], m[keep], v[keep], bz[keep], bf[keep]
            origin = origin[keep]
        org_hist.append(int(origin.sum()))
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
    ib = int(np.argmin(bf))
    ctx.log("%s | role-variants per rung %s | best row origin %d | best %.4f"
            % (diag, org_hist, int(origin[ib]), float(bf.min())))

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

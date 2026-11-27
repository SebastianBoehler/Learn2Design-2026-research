import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    t_end_all = T0 + total
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    dim = ctx.dim

    def clipx(X):
        return np.clip(X, lb + 1e-4 * span, ub - 1e-4 * span)

    def pad(X):
        n = X.shape[0]
        r = (-n) % 64
        if r:
            X = np.concatenate([X, X[np.arange(r) % n]], 0)
        return X

    def evalx(X):
        out = []
        for i in range(0, X.shape[0], 64):
            f, _ = ctx.eval_x(X[i:i + 64])
            out.append(np.asarray(f))
        return np.concatenate(out)

    def locked_mask(X):
        d = np.abs(X - 180.0 * np.round(X / 180.0))
        return tm[None, :] & (d < 0.05)

    # 1. all transplants + snapped variants
    X0 = clipx(np.asarray(ctx.transplant_all(), float))
    Xs = X0.copy()
    d = np.abs(Xs - 180.0 * np.round(Xs / 180.0))
    snap = tm[None, :] & (d < 3.0)
    Xs[snap] = 180.0 * np.round(Xs[snap] / 180.0)
    Xs = clipx(Xs)
    # snapped values at the bound: clip pulls them 1e-4 inward, stays resonant within 0.05 deg
    C = pad(np.concatenate([X0, Xs], 0))
    f = evalx(C)
    f = np.where(np.isfinite(f), f, 1e9)
    order = np.argsort(f)
    ctx.log("initial best merit", float(f[order[0]]), "n", C.shape[0])

    # dedupe by exact row
    def top_rows(X, fm, k):
        o = np.argsort(fm)
        seen, idx = set(), []
        for i in o:
            key = np.round(X[i], 3).tobytes()
            if key in seen:
                continue
            seen.add(key)
            idx.append(i)
            if len(idx) >= k:
                break
        while len(idx) % 64:
            idx.append(idx[len(idx) % max(1, len(idx))])
        return X[idx], fm[idx]

    P, fp = top_rows(C, f, 256)

    groups = {}
    for j, k in enumerate(ctx.keys):
        groups.setdefault(k.split("|")[0], []).append(j)
    glist = [np.array(v) for v in groups.values()]
    rng = ctx.rng

    def recombine(P, fp, ntop, nchild):
        top = P[:ntop]
        kids = np.empty((nchild, dim))
        for c in range(nchild):
            ps = rng.integers(0, ntop, size=2 if rng.random() < 0.7 else 3)
            kid = top[ps[0]].copy()
            for g in glist:
                kid[g] = top[ps[rng.integers(0, len(ps))]][g]
            kids[c] = kid
        kids = clipx(kids)
        fk = evalx(kids)
        fk = np.where(np.isfinite(fk), fk, 1e9)
        X = np.concatenate([P, kids], 0)
        fm = np.concatenate([fp, fk])
        return X, fm

    def run(X, mask, tscale, t_stop, lr_hi, lr_lo, t_start):
        z = np.asarray(ctx.to_z(X), float)
        m = np.zeros_like(z)
        v = np.zeros_like(z)
        s = 0
        fm = None
        gscale = np.ones_like(z)
        gscale[mask] = 0.0
        gscale[:, tm] = np.where(mask[:, tm], 0.0, 1.0)
        tcol = np.zeros_like(z)
        tcol[:, tm] = 1.0
        while ctx.elapsed() < t_stop:
            s += 1
            fm, g = ctx.eval_z(z)
            fm = np.asarray(fm)
            g = np.nan_to_num(np.asarray(g))
            g = g * gscale
            m, v, dr = ctx.adam(m, v, g, s)
            frac = min(1.0, (ctx.elapsed() - t_start) / max(1e-6, t_stop - t_start))
            lr = lr_hi * (1 - frac) + lr_lo * frac
            step = lr * np.asarray(dr)
            if tscale != 1.0:
                step = step * np.where(tcol > 0, tscale, 1.0)
            # frozen tunings: no movement at all
            step = np.where((gscale == 0.0) & (tcol > 0), 0.0, step)
            z = z - step
        return np.asarray(ctx.to_x(z)), fm

    def span_t(frac):
        return T0 + total * frac

    # stage 1: 256 rows, lock frozen
    t = ctx.elapsed()
    X1, _ = run(P, locked_mask(P), 1.0, span_t(0.30), 0.12, 0.05, t)
    X1 = clipx(X1)
    f1 = evalx(X1)
    f1 = np.where(np.isfinite(f1), f1, 1e9)
    P1, fp1 = top_rows(np.concatenate([P, X1]), np.concatenate([fp, f1]), 128)
    ctx.log("after stage1", float(fp1.min()))

    # recombination
    X, fm = recombine(P1, fp1, 64, 128)
    P2, fp2 = top_rows(X, fm, 128)
    ctx.log("after recombine", float(fp2.min()))

    # stage 2: 128 rows, frozen
    t = ctx.elapsed()
    X2, _ = run(P2, locked_mask(P2), 1.0, span_t(0.58), 0.08, 0.03, t)
    X2 = clipx(X2)
    f2 = evalx(X2)
    f2 = np.where(np.isfinite(f2), f2, 1e9)
    P3, fp3 = top_rows(np.concatenate([P2, X2]), np.concatenate([fp2, f2]), 64)
    ctx.log("after stage2", float(fp3.min()))

    # second recombination
    X, fm = recombine(P3, fp3, 32, 64)
    P4, fp4 = top_rows(X, fm, 64)

    # stage 3: 32 best frozen, 32 best with tunings released slowly (alternate in rounds)
    P5 = np.concatenate([P4[:32], P4[:32]], 0)
    mask = locked_mask(P5)
    # frozen half keeps mask; released half has no mask and a reduced tuning step
    mask[32:] = False
    # run frozen/released with distinct tuning scale: handle by two sequential halves in one batch
    # (tscale applies to released rows only through mask: frozen rows are zeroed regardless)
    while True:
        t = ctx.elapsed()
        if t >= t_end_all:
            break
        P5, _ = run(P5, mask, 0.25, min(t_end_all, t + 0.35 * (t_end_all - t) + 20.0), 0.04, 0.015, t)
        P5 = clipx(P5)
        mask = locked_mask(P5)
        mask[32:] = False

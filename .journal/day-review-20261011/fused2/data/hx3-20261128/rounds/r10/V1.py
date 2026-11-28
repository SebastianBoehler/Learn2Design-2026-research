import numpy as np


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    D = lb.shape[0]
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)
    seen, keep = set(), []
    for i in range(X0.shape[0]):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    # resonant variants of a random subset add coverage
    nres = min(128, XU.shape[0])
    sel = rng.choice(XU.shape[0], nres, replace=False)
    XR = np.clip(np.asarray(ctx.resonate(XU[sel]), float), lo, hi)
    XU = np.concatenate([XU, XR], 0)

    def padz(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[rng.integers(0, A.shape[0], r)]], 0)
        return A

    Z = np.clip(np.nan_to_num(np.asarray(ctx.to_z(XU), float)), -14, 14)
    Z = padz(Z)

    # component blocks
    comps = {}
    for j, k in enumerate(ctx.keys):
        comps.setdefault(str(k).split("|")[0], []).append(j)
    blocks = [np.array(v) for v in comps.values()]

    def ev(z):
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.concatenate(gs))
        return f, g

    # initial full-fidelity screen of all starts
    f0, _ = ev(Z)
    o = np.argsort(f0)[:384]
    z = Z[o]
    z = padz(z)
    P = z.shape[0]
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    bf = np.full(P, 1e9)
    bz = z.copy()
    s = 0
    ctx.log("init screen best", float(f0.min()), "t", round(ctx.elapsed() - T0, 1))

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step():
        nonlocal z, m, v, s, bf, bz
        s += 1
        f, g = ev(z)
        imp = f < bf
        bf = np.where(imp, f, bf)
        bz[imp] = z[imp]
        m, v, dr = ctx.adam(m, v, g, s)
        z = np.clip(z - lr_now() * np.asarray(dr), -14, 14)

    def shrink(k):
        nonlocal z, m, v, bf, bz
        o = np.argsort(bf)[:k]
        z, m, v, bf, bz = z[o], m[o], v[o], bf[o], bz[o]

    def refresh(frac_new, n_elite):
        nonlocal z, m, v, bf, bz
        o = np.argsort(bf)
        P = z.shape[0]
        nn = max(1, int(frac_new * P))
        nn = min(nn, P - n_elite)
        el = o[:n_elite]
        bad = o[-nn:]
        E = bz[el]
        sd = E.std(0) + 0.02
        for t, b in enumerate(bad):
            if t % 2 == 0:
                child = E[rng.integers(0, len(el))].copy()
                for blk in blocks:
                    child[blk] = E[rng.integers(0, len(el)), blk]
                child += 0.2 * sd * rng.standard_normal(D)
            else:
                child = E[rng.integers(0, len(el))] + 0.7 * sd * rng.standard_normal(D)
            z[b] = np.clip(child, -14, 14)
            m[b] = 0.0
            v[b] = 0.0
            bf[b] = 1e9
            bz[b] = z[b]

    # phase 1: wide full-fidelity descent on 384
    k = 0
    while ctx.elapsed() - T0 < 0.22 * total:
        step()
        k += 1
        if k % 20 == 0:
            refresh(0.25, 24)
    shrink(192)
    ctx.log("shrink 192", float(bf.min()), "t", round(ctx.elapsed() - T0, 1))
    while ctx.elapsed() - T0 < 0.5 * total:
        step()
        k += 1
        if k % 20 == 0:
            refresh(0.25, 24)
    shrink(96)
    ctx.log("shrink 96", float(bf.min()), "t", round(ctx.elapsed() - T0, 1))
    while True:
        step()
        k += 1
        rem = ctx.remaining()
        if k % 20 == 0 and rem > 0.12 * total:
            refresh(0.25, 16)
            ctx.log("refresh", float(bf.min()))
        elif rem < 0.1 * total and k % 10 == 0:
            # tail: restart rows from best iterates
            z = bz.copy()
            m[:] = 0.0
            v[:] = 0.0

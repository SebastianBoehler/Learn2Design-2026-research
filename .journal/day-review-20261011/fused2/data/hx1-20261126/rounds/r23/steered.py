import numpy as np

def search(ctx):
    kinds = list(ctx.kinds)
    pidx = np.array([i for i, k in enumerate(kinds) if k == "power"], dtype=int)
    tmask = np.asarray(ctx.tuning_mask).astype(bool)
    free = (~tmask).astype(float)
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)

    def ev_z(Z):
        n = Z.shape[0]
        out_f = []; out_g = []
        for i in range(0, n, 256):
            c = Z[i:i + 256]
            m = c.shape[0]
            pad = (-m) % 64
            if pad:
                c = np.concatenate([c, np.repeat(c[-1:], pad, 0)], 0)
            f, g = ctx.eval_z(c)
            out_f.append(np.asarray(f)[:m]); out_g.append(np.asarray(g)[:m])
        f = np.concatenate(out_f); g = np.concatenate(out_g)
        f = np.where(np.isfinite(f), f, 1e6)
        g = np.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb, ub)
    f0, _ = ev_z(ctx.to_z(X0))

    # power projection for infeasible rows
    bad = np.where(f0 >= 1000)[0]
    if len(bad) and len(pidx):
        bad = bad[np.argsort(f0[bad])][:768]
        lo = np.zeros(len(bad)); hi = np.ones(len(bad))
        base = X0[bad]
        for _ in range(6):
            mid = 0.5 * (lo + hi)
            Xt = base.copy()
            Xt[:, pidx] = lb[pidx] + (base[:, pidx] - lb[pidx]) * mid[:, None]
            ft, _ = ev_z(ctx.to_z(Xt))
            ok = ft < 1000
            lo = np.where(ok, mid, lo); hi = np.where(ok, hi, mid)
        Xt = base.copy()
        Xt[:, pidx] = lb[pidx] + (base[:, pidx] - lb[pidx]) * lo[:, None]
        X0[bad] = Xt
        f0, _ = ev_z(ctx.to_z(X0))

    order = np.argsort(f0)
    feas = [i for i in order if f0[i] < 1000]
    if len(feas) < 64:
        feas = list(order)
    n = 192
    active = feas[:n]
    pool = list(feas[n:])
    while len(active) < n:
        active.append(active[len(active) % max(1, len(active))])
    Zall = ctx.to_z(X0)
    Zb = Zall[active].copy()
    fb, gb = ev_z(Zb)
    gb = gb * free
    m = np.zeros_like(Zb); v = np.zeros_like(Zb)
    lr = np.full(n, 0.1)
    t = 0
    while True:
        t += 1
        m2, v2, d = ctx.adam(m, v, gb, t)
        d = np.asarray(d) * free
        Zn = Zb - lr[:, None] * d
        fn, gn = ev_z(Zn)
        gn = gn * free
        acc = fn < fb
        Zb[acc] = Zn[acc]; fb[acc] = fn[acc]; gb[acc] = gn[acc]
        m[acc] = np.asarray(m2)[acc]; v[acc] = np.asarray(v2)[acc]
        lr = np.where(acc, np.minimum(lr * 1.15, 0.3), lr * 0.5)
        dead = np.where(lr < 2e-3)[0]
        if len(dead) and pool:
            take = min(len(dead), len(pool), 64)
            rows = dead[:take]
            idx = [pool.pop(0) for _ in range(take)]
            Zb[rows] = Zall[idx]
            fr, gr = ev_z(Zb[rows])
            fb[rows] = fr; gb[rows] = gr * free
            m[rows] = 0; v[rows] = 0; lr[rows] = 0.1
        elif len(dead):
            lr[dead] = 0.05
            m[dead] = 0; v[dead] = 0
        if t % 50 == 0:
            ctx.log("step", t, "best", float(np.min(fb)), "t", ctx.elapsed())

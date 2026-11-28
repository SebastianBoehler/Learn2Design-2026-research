import numpy as np

def search(ctx):
    dim = ctx.dim
    rng = ctx.rng
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tmask = np.asarray(ctx.tuning_mask, bool)
    nt = ~tmask
    span = ub - lb

    def u_to_z(u, eps_nt=1e-4, eps_t=1e-6):
        e = np.where(tmask, eps_t, eps_nt)
        u = np.clip(u, e, 1 - e)
        return np.log(u / (1 - u))

    def ev(Z):
        n = len(Z)
        out_f = []
        out_g = []
        i = 0
        while i < n:
            c = Z[i:i + 512]
            k = len(c)
            pad = (-k) % 64
            if pad:
                c = np.concatenate([c, np.repeat(c[:1], pad, 0)], 0)
            f, g = ctx.eval_z(c)
            out_f.append(np.asarray(f)[:k])
            out_g.append(np.asarray(g)[:k])
            i += 512
        f = np.concatenate(out_f)
        g = np.nan_to_num(np.concatenate(out_g), nan=0.0, posinf=0.0, neginf=0.0)
        f = np.nan_to_num(f, nan=1e9, posinf=1e9)
        return f, g

    # blocks by component
    groups = {}
    for i, k in enumerate(ctx.keys):
        groups.setdefault(k.split("|")[0], []).append(i)
    blocks = [np.array(v) for v in groups.values()]

    # initial archive from raw transplants
    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(X0, lb, ub)
    Z0 = u_to_z((X0 - lb) / span)
    f0, _ = ev(Z0)
    order = np.argsort(f0)
    AZ = Z0[order]
    Af = f0[order]

    def dedupe(Z, f, keep):
        o = np.argsort(f)
        Z = Z[o]
        f = f[o]
        cand = min(len(Z), 700)
        U = 1 / (1 + np.exp(-Z[:cand][:, nt]))
        sel = []
        for i in range(cand):
            if len(sel) >= keep:
                break
            if sel:
                d = np.sqrt(np.mean((U[sel] - U[i]) ** 2, axis=1))
                if d.min() < 0.01:
                    continue
            sel.append(i)
        sel = np.array(sel, int)
        return Z[sel], f[sel]

    AZ, Af = dedupe(AZ, Af, 192)

    def freeze_adam(Z, steps, lrs):
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        bestZ = Z.copy()
        bestf = np.full(len(Z), np.inf)
        z = Z.copy()
        for s in range(1, steps + 2):
            f, g = ev(z)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestZ[imp] = z[imp]
            if s > steps:
                break
            m, v, d = ctx.adam(m, v, g, s)
            d = np.asarray(d)
            d[:, tmask] = 0.0
            z = z - lrs * d
        return bestZ, bestf

    gen = 0
    while ctx.remaining() > 0.2 * ctx.budget:
        gen += 1
        P = len(AZ)
        w = np.exp(-np.arange(P) / max(P / 3.0, 1.0))
        w /= w.sum()
        nchild = 256
        sigma = 0.35 * max(0.3, ctx.remaining() / ctx.budget)
        C = np.empty((nchild, dim))
        for c in range(nchild):
            a, b = rng.choice(P, 2, p=w)
            child = AZ[a].copy()
            for blk in blocks:
                if rng.random() < 0.3:
                    child[blk] = AZ[b][blk]
            noisy = (rng.random(dim) < 0.3) & nt
            child[noisy] += sigma * rng.standard_normal(noisy.sum())
            flip = tmask & (rng.random(dim) < 0.02)
            child[flip] *= -1
            C[c] = child
        CZ, Cf = freeze_adam(C, 3, 0.1)
        AZ, Af = dedupe(np.concatenate([AZ, CZ]), np.concatenate([Af, Cf]), 192)
        ctx.log("gen", gen, "best", float(Af[0]), "t", round(ctx.elapsed()))

    # late polish: tunings unfrozen, small lr
    top = AZ[:64].copy()
    m = np.zeros_like(top)
    v = np.zeros_like(top)
    s = 0
    while True:
        s += 1
        f, g = ev(top)
        m, v, d = ctx.adam(m, v, g, s)
        lr = 0.03 * max(0.2, ctx.remaining() / (0.2 * ctx.budget + 1e-9))
        step = lr * np.asarray(d)
        step[:, tmask] *= 0.1
        top = top - step

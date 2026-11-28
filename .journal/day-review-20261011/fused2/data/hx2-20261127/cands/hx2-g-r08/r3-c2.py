import numpy as np

def search(ctx):
    dim = ctx.dim
    rng = ctx.rng
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tmask = np.asarray(ctx.tuning_mask, bool)
    nt = ~tmask
    span = ub - lb
    B = ctx.budget

    def u_to_z(u, eps_nt=1e-4, eps_t=1e-6):
        e = np.where(tmask, eps_t, eps_nt)
        u = np.clip(u, e, 1 - e)
        return np.log(u / (1 - u))

    def ev(Z):
        n = len(Z)
        of, og = [], []
        i = 0
        while i < n:
            c = Z[i:i + 512]
            k = len(c)
            pad = (-k) % 64
            if pad:
                c = np.concatenate([c, np.repeat(c[:1], pad, 0)], 0)
            f, g = ctx.eval_z(c)
            of.append(np.asarray(f)[:k])
            og.append(np.asarray(g)[:k])
            i += 512
        f = np.nan_to_num(np.concatenate(of), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.concatenate(og), nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    groups = {}
    for i, k in enumerate(ctx.keys):
        groups.setdefault(k.split("|")[0], []).append(i)
    blocks = [np.array(v) for v in groups.values()]

    def dedupe(Z, f, keep, thr=0.015, cand_max=1500):
        o = np.argsort(f)
        Z = Z[o]
        f = f[o]
        cand = min(len(Z), cand_max)
        U = 1 / (1 + np.exp(-Z[:cand][:, nt]))
        sel = []
        for i in range(cand):
            if len(sel) >= keep:
                break
            if sel:
                d = np.sqrt(np.mean((U[sel] - U[i]) ** 2, axis=1))
                if d.min() < thr:
                    continue
            sel.append(i)
        sel = np.array(sel, int)
        return Z[sel], f[sel]

    def adam_run(Z, steps, lr0, lr1, tscale=0.0):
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
            d = np.array(d)
            d[:, tmask] *= tscale
            lr = lr0 + (lr1 - lr0) * (s - 1) / max(steps - 1, 1)
            z = z - lr * d
        return bestZ, bestf

    def merge(AZ, Af, NZ, Nf, keep=128):
        return dedupe(np.concatenate([AZ, NZ]), np.concatenate([Af, Nf]), keep, thr=0.01)

    # ---- phase 0: library transplants
    X0 = np.clip(np.asarray(ctx.transplant_all(), float), lb, ub)
    Z0 = u_to_z((X0 - lb) / span)
    f0, _ = ev(Z0)
    DZ, Df = dedupe(Z0, f0, 400)
    ctx.log("donors", len(DZ), "raw best", float(Df[0]))

    # ---- phase A: frozen-lock halving
    AZ, Af = dedupe(Z0, f0, 512)
    AZ, Af = adam_run(AZ, 30, 0.2, 0.08)
    AZ, Af = dedupe(AZ, Af, 128, thr=0.01)
    AZ, Af = adam_run(AZ, 60, 0.1, 0.02)
    AZ, Af = dedupe(AZ, Af, 128, thr=0.01)
    ctx.log("A best", float(Af[0]), "t", round(ctx.elapsed()))

    gen = 0
    stall = 0
    best = float(Af[0])
    since_deep = 0
    while ctx.remaining() > 0.10 * B:
        gen += 1
        since_deep += 1
        P = len(AZ)
        w = np.exp(-np.arange(P) / max(P / 3.0, 1.0))
        w /= w.sum()
        boost = 1.0 + min(stall, 12) * 0.12
        sigma = 0.15 * boost
        pswap = min(0.3 * boost, 0.6)
        n_norm, n_don = 96, 32
        C = np.empty((n_norm + n_don, dim))
        for c in range(n_norm + n_don):
            a, b = rng.choice(P, 2, p=w)
            child = AZ[a].copy()
            if c < n_norm:
                src = AZ[b]
                ps = pswap
            else:
                src = DZ[rng.integers(len(DZ))]
                ps = 0.25
            for blk in blocks:
                if rng.random() < ps:
                    child[blk] = src[blk]
            noisy = (rng.random(dim) < 0.25) & nt
            child[noisy] += sigma * rng.standard_normal(noisy.sum())
            C[c] = child
        CZ, Cf = adam_run(C, 8, 0.12, 0.04)
        AZ, Af = merge(AZ, Af, CZ, Cf)

        # deepening burst on the top designs
        if since_deep >= 8 and ctx.remaining() > 0.15 * B:
            since_deep = 0
            k = min(64, len(AZ))
            TZ, Tf = adam_run(AZ[:k].copy(), 40, 0.04, 0.01)
            AZ, Af = merge(AZ, Af, TZ, Tf)

        # stall: broad exploration with fresh donors
        if stall >= 10 and ctx.remaining() > 0.2 * B:
            idx = rng.choice(len(Z0), size=min(128, len(Z0)), replace=False)
            RZ, Rf = adam_run(Z0[idx].copy(), 30, 0.2, 0.08)
            RZ, Rf = dedupe(RZ, Rf, 64, thr=0.01)
            RZ, Rf = adam_run(RZ, 60, 0.1, 0.02)
            AZ, Af = merge(AZ, Af, RZ, Rf)
            DZ = np.concatenate([DZ[:300], RZ[:100]])
            stall = 0
            ctx.log("restart at gen", gen, "best", float(Af[0]))

        if float(Af[0]) < best - 1e-4:
            best = float(Af[0])
            stall = 0
        else:
            stall += 1
        if gen % 5 == 0:
            ctx.log("gen", gen, "best", float(Af[0]), "stall", stall, "t", round(ctx.elapsed()))

    # ---- final: gentle joint polish of top designs
    top, _ = dedupe(AZ, Af, 64, thr=0.02)
    pad = (-len(top)) % 64
    if pad:
        top = np.concatenate([top, np.repeat(top[:1], pad, 0)], 0)
    m = np.zeros_like(top)
    v = np.zeros_like(top)
    s = 0
    while True:
        s += 1
        f, g = ev(top)
        m, v, d = ctx.adam(m, v, g, s)
        d = np.array(d)
        d[:, tmask] *= 0.05
        lr = 0.05 * max(0.2, ctx.remaining() / (0.10 * B + 1e-9))
        top = top - lr * d

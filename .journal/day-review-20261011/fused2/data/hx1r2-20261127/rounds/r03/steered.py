import numpy as np
from scipy.linalg import cho_factor, cho_solve


def search(ctx):
    tm = np.asarray(ctx.tuning_mask, dtype=bool)
    nt = np.where(~tm)[0]
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    rng = ctx.rng
    comps = [k.split("|")[0] for k in ctx.keys]
    ucomp = sorted(set(comps))
    cidx = [np.array([i for i, c in enumerate(comps) if c == u and not tm[i]], dtype=int)
            for u in ucomp]
    cidx = [c for c in cidx if len(c) > 0]
    tb = [0.4]  # seconds per 64-row eval (updated)

    def pad(Z):
        n = len(Z)
        r = (-n) % 64
        if r:
            Z = np.concatenate([Z, Z[rng.integers(0, n, r)]], axis=0)
        return Z

    def run(Z, steps, scale):
        Z = pad(np.array(Z, dtype=float))
        n = len(Z)
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        bf = np.full(n, np.inf)
        bz = Z.copy()
        t0 = ctx.elapsed()
        for s in range(1, steps + 1):
            f, g = ctx.eval_z(Z)
            f = np.asarray(f)
            b = f < bf
            bf[b] = f[b]
            bz[b] = Z[b]
            g = np.nan_to_num(np.array(g, dtype=float))
            g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            Z = Z - scale * ctx.lr(s, steps) * np.asarray(d)
            Z = np.clip(Z, -30, 30)
        f, _ = ctx.eval_z(Z)
        f = np.asarray(f)
        b = f < bf
        bf[b] = f[b]
        bz[b] = Z[b]
        tb[0] = (ctx.elapsed() - t0) / ((steps + 1) * (n // 64))
        return bz, bf

    def unit(Z):
        X = np.asarray(ctx.to_x(Z))
        return ((X - lb) / (ub - lb))[:, nt]

    # ---- stage 0: resonant library transplants
    X0 = np.asarray(ctx.resonate(ctx.transplant_all()))
    Z0 = np.clip(np.asarray(ctx.to_z(X0), dtype=float), -30, 30)
    Z0 = pad(Z0)
    f0, _ = ctx.eval_z(Z0)
    f0 = np.asarray(f0)
    order = np.argsort(f0)
    top = list(order[:384])
    rest = order[384:]
    if len(rest) > 0:
        top += list(rng.choice(rest, size=min(128, len(rest)), replace=False))
    Zs = Z0[np.array(top)]
    Zr, fr = run(Zs, 60, 1.0)
    DU = [u for u in unit(Zs)]
    DY = list(fr)
    AZ = list(Zr)
    AF = list(fr)
    ctx.log("stage0 best", float(np.min(fr)))

    reserve = 160.0
    nsel = 256
    gsteps = 40
    while True:
        est = (nsel // 64) * (gsteps + 1) * tb[0] + 8
        if ctx.remaining() < reserve + est:
            break
        # surrogate fit
        U = np.array(DU)
        y = np.clip(np.array(DY), -1.5, 3.0)
        mu0 = y.mean()
        sd = y.std() + 1e-6
        sub = U[rng.choice(len(U), size=min(300, len(U)), replace=False)]
        d2 = ((sub[:, None, :] - sub[None, :, :]) ** 2).sum(-1)
        ls = np.sqrt(np.median(d2[d2 > 0])) if np.any(d2 > 0) else 1.0
        def kern(A, B):
            dd = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
            return np.exp(-np.maximum(dd, 0) / (2 * ls * ls))
        K = kern(U, U) + 0.05 * np.eye(len(U))
        cf = cho_factor(K)
        alpha = cho_solve(cf, y - mu0)
        # offspring
        AFa = np.array(AF)
        ordr = np.argsort(AFa)[:128]
        w = np.exp(-np.arange(len(ordr)) / 40.0)
        w /= w.sum()
        AZa = np.array(AZ)
        C = 3000
        pa = ordr[rng.choice(len(ordr), size=C, p=w)]
        pb = ordr[rng.choice(len(ordr), size=C, p=w)]
        Zc = AZa[pa].copy()
        for j in range(C):
            for ci in cidx:
                r = rng.random()
                if r < 0.35:
                    Zc[j, ci] = AZa[pb[j], ci]
                elif r < 0.5:
                    Zc[j, ci] = Zc[j, ci] + rng.normal(0, 0.5, len(ci))
        Zc[:, tm] = AZa[pa][:, tm]
        Uc = unit(Zc)
        Ks = kern(Uc, U)
        mu = mu0 + Ks @ alpha
        var = np.maximum(1.0 - np.sum(Ks * cho_solve(cf, Ks.T).T, axis=1), 0)
        acq = mu - 0.7 * sd * np.sqrt(var)
        pick = np.argsort(acq)[:nsel]
        Zn = Zc[pick]
        Zrn, frn = run(Zn, gsteps, 0.5)
        DU += [u for u in Uc[pick]]
        DY += list(frn[:nsel])
        AZ += list(Zrn[:nsel])
        AF += list(frn[:nsel])
        ctx.log("gen best", float(np.min(frn)), "pred", float(mu[pick].mean()),
                "got", float(np.median(frn)))

    # ---- polish best designs until budget ends
    AFa = np.array(AF)
    AZa = np.array(AZ)
    ordr = np.argsort(AFa)[:64]
    Zp = AZa[ordr]
    while True:
        steps = max(20, int(max(ctx.remaining(), 10) / max(tb[0], 0.05)))
        Zp, fp = run(Zp, steps, 0.4)

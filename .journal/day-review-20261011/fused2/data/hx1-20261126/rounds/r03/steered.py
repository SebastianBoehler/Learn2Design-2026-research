import numpy as np
import time
from scipy.linalg import cho_factor, cho_solve, solve_triangular


def search(ctx):
    rng = ctx.rng
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    w = ub - lb
    dim = ctx.dim
    tmask = np.asarray(ctx.tuning_mask, bool)
    free = w > 0
    eps = 1e-6

    def clipx(X):
        X = np.nan_to_num(np.asarray(X, float), nan=0.0)
        X = np.where(np.isfinite(X), X, 0.5 * (lb + ub))
        return np.clip(X, lb + eps * w, ub - eps * w)

    def to_z(X):
        return ctx.to_z(clipx(X))

    def refine(Z, steps, lrscale=1.0, stop_rem=20.0):
        n = len(Z)
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, Z[rng.integers(0, n, pad)]], 0)
        outZ = np.empty_like(Z)
        outf = np.empty(len(Z))
        for c in range(0, len(Z), 64):
            z = Z[c:c + 64].copy()
            m = np.zeros_like(z)
            v = np.zeros_like(z)
            bz = z.copy()
            bf = np.full(64, 1e9)
            for s in range(1, steps + 1):
                if ctx.remaining() < stop_rem:
                    break
                f, g = ctx.eval_z(z)
                f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
                g = np.nan_to_num(np.asarray(g, float))
                imp = f < bf
                bz[imp] = z[imp]
                bf[imp] = f[imp]
                m, v, d = ctx.adam(m, v, g, s)
                z = z - lrscale * ctx.lr(s, steps) * d
            outZ[c:c + 64] = bz
            outf[c:c + 64] = bf
        return outZ[:n], outf[:n]

    # ---- initial pool: library transplants
    X0 = clipx(ctx.transplant_all())
    if len(X0) > 768:
        X0 = X0[rng.permutation(len(X0))[:768]]
    n0 = len(X0)
    Zr, fr = refine(to_z(X0), 30)
    Xstart = [x for x in X0]
    Xref = [x for x in ctx.to_x(Zr)]
    fs = list(fr)
    Xstart = list(Xstart)

    # component groups for crossover
    comps = {}
    for i, k in enumerate(ctx.keys):
        comps.setdefault(str(k).split("|")[0], []).append(i)
    groups = [np.array(v) for v in comps.values()]

    def feats(X):
        U = (np.asarray(X) - lb) / np.where(free, w, 1.0)
        return U[:, free]

    def fit():
        F = feats(np.array(Xstart))
        y = np.minimum(np.array(fs), 3.0)
        mu, sd = y.mean(), y.std() + 1e-9
        yn = (y - mu) / sd
        idx = rng.integers(0, len(F), (300, 2))
        d = np.linalg.norm(F[idx[:, 0]] - F[idx[:, 1]], axis=1)
        d = d[d > 0]
        ell = np.median(d) if len(d) else 1.0
        D2 = ((F[:, None, :] - F[None, :, :]) ** 2).sum(-1) if len(F) <= 600 else None
        if D2 is None:
            sq = (F ** 2).sum(1)
            D2 = np.maximum(sq[:, None] + sq[None, :] - 2 * F @ F.T, 0)
        K = np.exp(-D2 / (2 * ell ** 2)) + 0.05 * np.eye(len(F))
        cf = cho_factor(K, lower=True)
        alpha = cho_solve(cf, yn)
        return F, ell, cf, alpha, mu, sd

    def score(model, C):
        F, ell, cf, alpha, mu, sd = model
        Fc = feats(C)
        sqa = (Fc ** 2).sum(1)
        sqb = (F ** 2).sum(1)
        D2 = np.maximum(sqa[:, None] + sqb[None, :] - 2 * Fc @ F.T, 0)
        Ks = np.exp(-D2 / (2 * ell ** 2))
        mean = Ks @ alpha
        V = solve_triangular(cf[0], Ks.T, lower=True)
        var = np.maximum(1.05 - (V ** 2).sum(0), 1e-9)
        return mean - 1.0 * np.sqrt(var)

    def make_children(n):
        P = np.array(Xref)
        f = np.array(fs)
        order = np.argsort(f)
        K = min(len(order), 96)
        top = order[:K]
        C = np.empty((n, dim))
        for j in range(n):
            a, b = rng.choice(top, 2, replace=False)
            child = P[a].copy()
            for g in groups:
                if rng.random() < 0.5:
                    child[g] = P[b][g]
            nm = (~tmask) & free & (rng.random(dim) < 0.05)
            child[nm] += rng.normal(0, 0.05, nm.sum()) * w[nm]
            C[j] = child
        return clipx(C)

    # ---- surrogate-guided generations
    reserve = 330.0
    while ctx.remaining() > reserve:
        try:
            model = fit()
            C = make_children(4096)
            sc = score(model, C)
            pick = np.argsort(sc)[:64]
            Cs = C[pick]
        except Exception:
            Cs = make_children(64)
        Zc, fc = refine(to_z(Cs), 30, stop_rem=reserve * 0.5)
        Xr = ctx.to_x(Zc)
        for i in range(len(Cs)):
            Xstart.append(Cs[i])
            Xref.append(Xr[i])
            fs.append(fc[i])
        if len(fs) > 2000:
            keep = np.argsort(fs)[:1500]
            Xstart = [Xstart[i] for i in keep]
            Xref = [Xref[i] for i in keep]
            fs = [fs[i] for i in keep]
        ctx.log("pool", len(fs), "best", float(np.min(fs)))

    # ---- final polish: two stages
    order = np.argsort(fs)
    top = np.array([Xref[i] for i in order[:128]])
    t0 = time.time()
    Z1, f1 = refine(to_z(top), 5)
    per_step = max((time.time() - t0) / 10.0, 0.2)
    rem = ctx.remaining() - 15.0
    total_steps = max(int(rem / per_step), 10)
    s1 = max(int(total_steps * 0.3 / 2) , 5)
    Z1, f1 = refine(Z1, s1, lrscale=0.5, stop_rem=10.0)
    o = np.argsort(f1)[:64]
    Z2 = Z1[o]
    while True:
        Z2, f2 = refine(Z2, 400, lrscale=0.3, stop_rem=0.0)

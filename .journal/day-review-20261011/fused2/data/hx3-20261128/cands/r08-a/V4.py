import numpy as np


def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    ZMAX = 8.0

    def clean(f, g):
        f = np.asarray(f, dtype=np.float64).copy()
        g = np.asarray(g, dtype=np.float64).copy()
        f[~np.isfinite(f)] = 1e9
        g[~np.isfinite(g)] = 0.0
        return f, g

    def evalz(Z):
        n = Z.shape[0]
        pad = (-n) % 64
        if pad:
            Zp = np.concatenate([Z, Z[rng.integers(0, n, pad)]], axis=0)
        else:
            Zp = Z
        f, g = ctx.eval_z(Zp)
        f, g = clean(f, g)
        return f[:n], g[:n]

    # ---- seed population from transplants
    Zt = np.clip(np.asarray(ctx.to_z(ctx.transplant_all()), dtype=np.float64), -ZMAX, ZMAX)
    fs = []
    for i in range(0, Zt.shape[0], 64):
        f, _ = evalz(Zt[i:i + 64])
        fs.append(f)
    fs = np.concatenate(fs)
    order = np.argsort(fs)
    P = 128
    top = order[:96]
    rest = order[96:]
    if len(rest) >= P - 96:
        extra = rng.choice(rest, P - 96, replace=False)
    else:
        extra = rng.choice(order, P - 96, replace=True)
    idx = np.concatenate([top, extra])
    if len(idx) < P:
        idx = np.concatenate([idx, rng.choice(order, P - len(idx))])
    Z = Zt[idx].copy()
    if len(Zt) < 96:
        Z = Z + 0.05 * rng.standard_normal(Z.shape)
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    age = np.zeros(P, dtype=int)
    t = 0
    R = 40
    shrunk = False
    budget = float(ctx.budget)

    while True:
        t += 1
        frac = min(1.0, ctx.elapsed() / budget)
        lr = 0.2 * (0.08 ** frac)
        f, g = evalz(Z)
        age += 1
        m, v, d = ctx.adam(m, v, g, t)
        m = np.asarray(m); v = np.asarray(v); d = np.asarray(d)
        Z = np.clip(Z - lr * d, -ZMAX, ZMAX)

        # shrink to the best batch for the final polish
        if frac > 0.75 and not shrunk and Z.shape[0] > 64:
            o = np.argsort(f)[:64]
            Z, m, v, age = Z[o], m[o], v[o], age[o]
            shrunk = True
            continue

        if t % R == 0 and frac < 0.75:
            n = Z.shape[0]
            o = np.argsort(f)
            ne = max(8, n // 4)
            elite = Z[o[:ne]]
            mu = elite.mean(axis=0)
            D = elite - mu
            try:
                U, S, Vt = np.linalg.svd(D, full_matrices=False)
                k = min(8, len(S))
                comps = Vt[:k]
                sig = S[:k] / np.sqrt(max(ne - 1, 1))
            except Exception:
                comps = np.zeros((1, dim)); sig = np.zeros(1)
            bad = (f >= 900) | (age < R)
            cand = [i for i in o[::-1] if f[i] >= 900 or age[i] >= R]
            nrep = max(n // 4, int(np.sum(f >= 900)))
            for i in cand[:nrep]:
                e = elite[rng.integers(0, ne)]
                coef = rng.standard_normal(len(sig)) * sig * 0.7
                new = e + coef @ comps + 0.02 * rng.standard_normal(dim)
                Z[i] = np.clip(new, -ZMAX, ZMAX)
                m[i] = 0.0
                v[i] = 0.0
                age[i] = 0
        if t % 50 == 0:
            ctx.log("it", t, "best", float(np.min(f)), "t", round(ctx.elapsed(), 1))

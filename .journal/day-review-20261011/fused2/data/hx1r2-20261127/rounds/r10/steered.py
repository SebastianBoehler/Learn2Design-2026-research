import numpy as np

def prepare(train):
    tr = sorted([t for t in train if np.isfinite(t["loss"])], key=lambda t: t["loss"])
    top = tr[:150]
    pools = {}
    for t in top:
        for k, v in t["kv"].items():
            try:
                fv = float(v)
            except Exception:
                continue
            prop = k.split("|")[-1]
            pools.setdefault(prop, []).append(fv)
    return pools

def search(ctx):
    rng = ctx.rng
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    rg = ub - lb
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    pools = ctx.prepared or {}
    kinds = list(ctx.kinds)
    props = [k.split("|")[-1] for k in ctx.keys]
    W = 0.01
    EPS = 5e-4

    def clipx(X):
        return np.clip(X, lb + 1e-3 * rg, ub - 1e-3 * rg)

    # ---- constructed starts
    NC, NT = 320, 192
    Xc = np.zeros((NC, dim))
    for j in range(dim):
        vals = pools.get(props[j])
        kd = kinds[j]
        if vals:
            Xc[:, j] = rng.choice(np.asarray(vals), NC)
        else:
            Xc[:, j] = lb[j] + rg[j] * rng.random(NC)
        Xc[:, j] = np.clip(Xc[:, j], lb[j], ub[j])
        if "reflect" in kd:
            u = (Xc[:, j] - lb[j]) / rg[j]
            snap = rng.random(NC) < 0.5
            Xc[snap, j] = np.where(u[snap] > 0.5, ub[j], lb[j])
        if "power" in kd:
            Xc[:, j] = lb[j] + rg[j] * rng.uniform(0.1, 0.6, NC)
    Xc = clipx(Xc)
    Cc = rng.choice([-360.0, 360.0], size=(NC, dim))

    lib = sorted(ctx.library, key=lambda e: e["loss"])[:NT]
    Xt = np.array([ctx.transplant(e) for e in lib]) if lib else np.zeros((0, dim))
    Xt = clipx(Xt)
    if len(Xt):
        Xt_res = np.asarray(ctx.resonate(Xt))
        Ct = np.where(Xt_res >= 0, 360.0, -360.0)
    else:
        Ct = np.zeros((0, dim))
    X0 = np.vstack([Xc, Xt]); C = np.vstack([Cc, Ct])
    n = len(X0)
    n64 = (n + 63) // 64 * 64
    if n64 > n:
        extra = n64 - n
        X0 = np.vstack([X0, Xc[:extra]]); C = np.vstack([C, Cc[:extra]])
        n = n64

    P = np.zeros((n, dim))
    xi = (X0 - lb) / rg
    P[:, ~tm] = np.clip(np.log(xi[:, ~tm] / (1 - xi[:, ~tm])), -12, 12)
    # tuning offsets start at 0 (on resonance)

    def decode(P, C):
        X = lb + rg / (1.0 + np.exp(-np.clip(P, -30, 30)))
        T = np.clip(C + W * np.sinh(np.clip(P, -12, 12)), lb + EPS, ub - EPS)
        X[:, tm] = T[:, tm]
        return X

    def project(P, C):
        pt = P[:, tm]; c = C[:, tm]
        P[:, tm] = np.where(c > 0, np.clip(pt, -12, 0), np.clip(pt, 0, 12))
        P[:, ~tm] = np.clip(P[:, ~tm], -12, 12)
        return P

    def evalP(P, C):
        X = decode(P, C)
        f, g = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        dxdz = np.maximum((X - lb) * (ub - X) / rg, 1e-12)
        gp = g.copy()
        gt = g[:, tm] / dxdz[:, tm] * W * np.cosh(np.clip(P[:, tm], -12, 12))
        gp[:, tm] = gt
        return f, gp

    P = project(P, C)
    M = np.zeros_like(P); V = np.zeros_like(P)
    state = {"t": 0}

    def run(idx, t_end, lr0, lr1, tstart):
        nonlocal P, M, V
        span = max(t_end - tstart, 1e-6)
        f = None
        while ctx.elapsed() < t_end:
            frac = min(1.0, (ctx.elapsed() - tstart) / span)
            lr = lr0 + (lr1 - lr0) * frac
            state["t"] += 1
            f, g = evalP(P[idx], C[idx])
            m, v, d = ctx.adam(M[idx], V[idx], g, state["t"])
            M[idx] = m; V[idx] = v
            Pn = P[idx] - lr * np.asarray(d)
            P[idx] = project(Pn, C[idx])
        f, _ = evalP(P[idx], C[idx])
        return f

    T0 = ctx.elapsed()
    R = max(ctx.budget - T0, 60.0)
    idx = np.arange(n)
    t1 = T0 + 0.20 * R
    f = run(idx, t1, 0.2, 0.12, T0)
    order = np.argsort(f)
    idx = idx[order[:128]]
    t2 = T0 + 0.45 * R
    f = run(idx, t2, 0.15, 0.08, t1)
    order = np.argsort(f)
    idx = idx[order[:64]]
    t3 = T0 + 10.0 * R
    run(idx, t3, 0.10, 0.02, t2 if False else ctx.elapsed() - 0.0)

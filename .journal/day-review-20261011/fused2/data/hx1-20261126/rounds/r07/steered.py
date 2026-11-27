import numpy as np

def search(ctx):
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    comps = [k.split("|")[0] for k in ctx.keys]
    uc = {}
    gid = np.array([uc.setdefault(c, len(uc)) for c in comps])
    ng = len(uc)
    CL = 14.0
    scale = np.where(tm, 0.2, 1.0)

    def clipz(z):
        return np.clip(np.nan_to_num(z, nan=0.0, posinf=CL, neginf=-CL), -CL, CL)

    def pad(z):
        n = len(z)
        r = (-n) % 64
        if r:
            z = np.concatenate([z, z[rng.integers(0, n, r)]], 0)
        return z, n

    def refine(z, steps, lr0=1.0):
        z, n = pad(clipz(z))
        m = np.zeros_like(z); v = np.zeros_like(z)
        for s in range(1, steps + 1):
            f, g = ctx.eval_z(z)
            g = np.nan_to_num(np.asarray(g), nan=0.0, posinf=0.0, neginf=0.0)
            m, v, d = ctx.adam(m, v, g, s)
            z = clipz(z - lr0 * ctx.lr(s, steps) * d * scale)
        f, _ = ctx.eval_z(z)
        f = np.nan_to_num(np.asarray(f), nan=1e6, posinf=1e6)
        return z[:n], f[:n]

    # initial population from library transplants
    X0 = np.asarray(ctx.transplant_all())
    Z0 = clipz(ctx.to_z(np.clip(X0, lb, ub)))
    order = rng.permutation(len(Z0))
    Z0 = Z0[order]
    zs, fs = [], []
    for i in range(0, len(Z0), 64):
        if ctx.remaining() < 500:
            break
        z, f = refine(Z0[i:i + 64], 30)
        zs.append(z); fs.append(f)
    if not zs:
        z, f = refine(Z0[:64], 10); zs.append(z); fs.append(f)
    Z = np.concatenate(zs, 0); F = np.concatenate(fs, 0)

    NP = 128

    def unit(z):
        return 1.0 / (1.0 + np.exp(-z))

    def select(Z, F):
        o = np.argsort(F)
        keepZ, keepF, keepU = [], [], []
        for i in o:
            u = unit(Z[i])[~tm]
            dup = False
            for w in keepU:
                if np.mean(np.abs(u - w)) < 0.01:
                    dup = True; break
            if dup:
                continue
            keepZ.append(Z[i]); keepF.append(F[i]); keepU.append(u)
            if len(keepZ) >= NP:
                break
        return np.array(keepZ), np.array(keepF)

    Z, F = select(Z, F)
    ctx.log("init pool", len(Z), "best", F[0])

    def pick(n_pool):
        a = rng.integers(0, n_pool, 3)
        return a.min()  # pool sorted: lower index is better

    gen = 0
    while ctx.remaining() > 200:
        gen += 1
        P = len(Z)
        kids = np.zeros((128, dim))
        for c in range(128):
            a, b, d = pick(P), pick(P), pick(P)
            A, B, C = Z[a], Z[b], Z[d]
            if rng.random() < 0.6:
                sel = rng.random(ng) < 0.5
                mask = sel[gid]
                z = np.where(mask, A, B).copy()
            else:
                Fd = rng.uniform(0.3, 0.8)
                cr = rng.random(ng) < rng.uniform(0.3, 0.9)
                z = A.copy()
                upd = cr[gid] & ~tm
                z[upd] = A[upd] + Fd * (B[upd] - C[upd])
            z[~tm] += rng.normal(0, 0.1, (~tm).sum())
            # rare tuning moves to neighbouring resonance multiples of 180 deg
            flip = tm & (rng.random(dim) < 0.02)
            if flip.any():
                x = lb + span * unit(z)
                k = np.round(x / 180.0) + rng.choice([-2, -1, 1, 2], dim)
                xn = np.clip(180.0 * k, lb, ub)
                x = np.where(flip, xn, x)
                u = np.clip((x - lb) / span, 1e-7, 1 - 1e-7)
                z = np.where(flip, np.log(u / (1 - u)), z)
            kids[c] = z
        kz, kf = refine(kids, 25)
        Z, F = select(np.concatenate([Z, kz], 0), np.concatenate([F, kf], 0))
        if gen % 3 == 0:
            ctx.log("gen", gen, "best", F[0], "pool", len(Z), "left", int(ctx.remaining()))

    # final polish of the elite
    z = Z[:64]
    if len(z) < 64:
        z = np.concatenate([z, z[rng.integers(0, len(z), 64 - len(z))]], 0)
    total = 100000
    m = np.zeros_like(z); v = np.zeros_like(z); s = 0
    z = clipz(z)
    while True:
        s += 1
        f, g = ctx.eval_z(z)
        g = np.nan_to_num(np.asarray(g), nan=0.0, posinf=0.0, neginf=0.0)
        m, v, d = ctx.adam(m, v, g, s)
        z = clipz(z - 0.3 * ctx.lr(min(s, 600), 600) * d * scale)

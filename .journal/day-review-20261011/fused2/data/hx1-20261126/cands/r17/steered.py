import numpy as np

def search(ctx):
    dim = ctx.dim
    free = ~np.asarray(ctx.tuning_mask, bool)
    fm = free.astype(float)
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    rng = ctx.rng

    def ev(Z):
        n = len(Z)
        P = (-n) % 64
        if P:
            Z = np.concatenate([Z, np.repeat(Z[-1:], P, 0)], 0)
        M, G = ctx.eval_z(Z)
        M = np.asarray(M, float)[:n]
        G = np.asarray(G, float)[:n]
        G = np.nan_to_num(G, nan=0.0, posinf=0.0, neginf=0.0)
        bad = ~(M < 900)
        G[bad] = 0.0
        M = np.where(np.isfinite(M), M, 1e6)
        return M, G

    X = np.asarray(ctx.transplant_all(), float)
    span = ub - lb
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.asarray(ctx.to_z(X), float)
    Z = np.clip(Z, -14, 14)

    # Stage A: rank all transplants at full fidelity
    Ms = []
    for i in range(0, len(Z), 64):
        m, _ = ev(Z[i:i + 64])
        Ms.append(m)
    M0 = np.concatenate(Ms)
    order = np.argsort(M0)
    N = 256
    sel = order[:N]
    if len(sel) < N:
        sel = np.concatenate([sel, rng.choice(order, N - len(sel))])
    Zc = Z[sel].copy()
    bestM = M0[sel].copy()
    bestZ = Zc.copy()

    def full_adam(Zr, bM, bZ, steps):
        m = np.zeros_like(Zr); v = np.zeros_like(Zr)
        for s in range(1, steps + 1):
            M, G = ev(Zr)
            imp = M < bM
            bM[imp] = M[imp]; bZ[imp] = Zr[imp]
            m, v, d = ctx.adam(m, v, G * fm, s)
            Zr = Zr - ctx.lr(s, steps) * d * fm
            Zr = np.clip(Zr, -14, 14)
        return Zr

    # Stage B: Adam on the top 256
    Zc = full_adam(Zc, bestM, bestZ, 120)

    K = 16
    cycle = 0
    while True:
        cycle += 1
        order = np.argsort(bestM)
        top = order[:64]
        Zb = bestZ[top].copy()
        Mb = bestM[top].copy()
        pool = order[:48]
        # subspaces
        D = np.zeros((64, K, dim))
        for b in range(64):
            others = rng.choice(pool, K, replace=False)
            diff = (bestZ[others] - Zb[b]) * fm
            nrm = np.linalg.norm(diff, axis=1, keepdims=True) + 1e-9
            D[b] = diff / nrm * np.sqrt(dim) * 0.1
        A = np.zeros((64, K))
        m = np.zeros_like(A); v = np.zeros_like(A)
        steps = 40
        for s in range(1, steps + 1):
            Zs = np.clip(Zb + np.einsum('bk,bkd->bd', A, D), -14, 14)
            M, G = ev(Zs)
            imp = M < Mb
            Mb[imp] = M[imp]
            # write back into global pool
            for j in np.where(imp)[0]:
                gi = top[j]
                if M[j] < bestM[gi]:
                    bestM[gi] = M[j]; bestZ[gi] = Zs[j]
            gA = np.einsum('bkd,bd->bk', D, G * fm)
            m, v, d = ctx.adam(m, v, gA, s)
            A = A - 0.5 * ctx.lr(s, steps) / 0.2 * d
        # full-dim refinement of current top 64 (from row bests)
        order = np.argsort(bestM)
        top = order[:64]
        Zr = bestZ[top].copy()
        bM = bestM[top].copy(); bZ = Zr.copy()
        full_adam(Zr, bM, bZ, 60)
        bestM[top] = np.minimum(bestM[top], bM)
        better = bM <= bestM[top]
        bestZ[top[better]] = bZ[better]

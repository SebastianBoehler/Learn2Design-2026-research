import numpy as np

def search(ctx):
    B = ctx.budget
    rng = ctx.rng
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, bool)

    def clean(f, g):
        f = np.nan_to_num(np.asarray(f, float), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.asarray(g, float), nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    def pad(Z):
        n = Z.shape[0]
        r = (-n) % 64
        if r:
            Z = np.concatenate([Z, Z[rng.integers(0, n, r)]], 0)
        return Z

    def zc(Z):
        return np.clip(Z, -12.0, 12.0)

    def run_adam(Z, steps, lowfi, lr0=0.2, lr1=0.02, tmax=None):
        m = np.zeros_like(Z); v = np.zeros_like(Z)
        bestf = np.full(Z.shape[0], 1e18); bestz = Z.copy()
        for s in range(1, steps + 1):
            if tmax is not None and ctx.elapsed() > tmax:
                break
            if lowfi:
                f, g = ctx.eval_z_lowfi(Z, 10)
            else:
                f, g = ctx.eval_z(Z)
            f, g = clean(f, g)
            imp = f < bestf
            bestf[imp] = f[imp]; bestz[imp] = Z[imp]
            m, v, d = ctx.adam(m, v, g, s)
            lr = lr0 + (lr1 - lr0) * (s - 1) / max(1, steps - 1)
            Z = zc(Z - lr * d)
        return bestz, bestf

    # ---- Phase 1: screening of library transplants
    Z = zc(ctx.to_z(np.asarray(ctx.transplant_all())))
    Z = pad(Z)
    tA = 0.38 * B
    Z, f = run_adam(Z, 80, True, tmax=tA)
    idx = np.argsort(f)[:256]
    Z = Z[idx]
    Z, f = run_adam(Z, 80, True, tmax=0.46 * B)
    idx = np.argsort(f)[:128]
    Z = pad(Z[idx])
    Z, f = run_adam(Z, 120, False, lr0=0.1, lr1=0.02, tmax=0.62 * B)
    idx = np.argsort(f)[:64]
    cur = Z[idx].copy(); curf = f[idx].copy()
    if cur.shape[0] < 64:
        cur = pad(cur); curf = np.concatenate([curf, np.full(cur.shape[0] - curf.shape[0], 1e18)])
        curf = curf[:64]
    ctx.log("phase1 done", ctx.elapsed(), float(np.min(curf)))

    # ---- Phase 2: basin hopping
    t0 = ctx.elapsed()
    stall = 0
    bestseen = float(np.min(curf))
    rnd = 0
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    tidx = np.where(tm)[0]
    while True:
        rnd += 1
        frac = min(1.0, max(0.0, (ctx.elapsed() - t0) / max(1.0, B - t0)))
        T = 0.05 * (0.1 ** frac)
        cand = cur.copy()
        for i in range(64):
            p = rng.choice([0.03, 0.1, 0.25])
            sg = rng.choice([0.3, 1.0, 2.0])
            mask = (rng.random(dim) < p) & (~tm)
            cand[i, mask] += sg * rng.standard_normal(mask.sum())
            if len(tidx) and rng.random() < 0.5:
                k = max(1, int(len(tidx) * rng.choice([0.02, 0.05, 0.15])))
                sel = rng.choice(tidx, k, replace=False)
                x = ctx.to_x(cand[i:i+1].repeat(64, 0))[0]
                x[sel] = np.clip(x[sel] + 180.0 * rng.choice([-1.0, 1.0], k), lb[sel], ub[sel])
                cand[i] = ctx.to_z(x[None, :].repeat(64, 0))[0]
        cand = zc(cand)
        nz, nf = run_adam(cand, 25, False, lr0=0.06, lr1=0.02)
        u = rng.random(64)
        acc = nf < curf - T * np.log(u + 1e-12) * (-1.0) * (-1.0) + 0.0
        acc = nf <= curf + (-T * np.log(u + 1e-12))
        cur[acc] = nz[acc]; curf[acc] = nf[acc]
        b = float(np.min(curf))
        if b < bestseen - 1e-4:
            bestseen = b; stall = 0
        else:
            stall += 1
        if stall >= 4:
            order = np.argsort(curf)
            k = 16
            worst = order[-k:]
            src = order[rng.integers(0, 8, k)]
            cur[worst] = cur[src]; curf[worst] = curf[src]
            stall = 0
        if rnd % 5 == 0:
            ctx.log("round", rnd, ctx.elapsed(), b)

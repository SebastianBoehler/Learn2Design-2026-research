import numpy as np


def search(ctx):
    rng = ctx.rng
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    r = ub - lb
    eps = 1e-3

    def clipx(X):
        return np.clip(X, lb + eps * r, ub - eps * r)

    def pad(Z):
        n = Z.shape[0]
        k = (-n) % 64
        if k:
            Z = np.concatenate([Z, np.repeat(Z[-1:], k, axis=0)], 0)
        return Z, n

    def ev(Z):
        Zp, n = pad(Z)
        outf, outg = [], []
        for i in range(0, Zp.shape[0], 256):
            f, g = ctx.eval_z(Zp[i:i + 256])
            outf.append(np.asarray(f))
            outg.append(np.asarray(g))
        f = np.concatenate(outf)[:n].astype(float)
        g = np.concatenate(outg)[:n].astype(float)
        f = np.where(np.isfinite(f), f, np.inf)
        g = np.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
        return f, g

    X0 = np.asarray(ctx.transplant_all(), float)
    try:
        Xr = np.asarray(ctx.resonate(X0), float)
        X0 = np.concatenate([X0, Xr], 0)
    except Exception:
        pass
    Z0 = ctx.to_z(clipx(X0))
    Z0 = np.nan_to_num(Z0)
    f0, g0 = ev(Z0)
    N = 128
    idx = np.argsort(f0)[:N]
    if len(idx) < N:
        idx = np.concatenate([idx, rng.integers(0, len(Z0), N - len(idx))])
    z = Z0[idx].copy()
    f = f0[idx].copy()
    g = g0[idx].copy()
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    cnt = np.zeros(N)
    lr = np.full(N, 0.1)
    fresh = np.zeros(N, bool)
    b1, b2 = 0.9, 0.999
    step = 0
    last_respawn = 0
    while True:
        step += 1
        m = b1 * m + (1 - b1) * g
        v = b2 * v + (1 - b2) * g * g
        cnt += 1
        mh = m / (1 - b1 ** np.minimum(cnt, 2000))[:, None]
        vh = v / (1 - b2 ** np.minimum(cnt, 2000))[:, None]
        d = mh / (np.sqrt(vh) + 1e-8)
        step_size = np.where(fresh, 0.0, lr)
        zn = np.clip(z - step_size[:, None] * d, -12, 12)
        fn, gn = ev(zn)
        acc = fn < f
        acc |= fresh & np.isfinite(fn)
        z = np.where(acc[:, None], zn, z)
        g = np.where(acc[:, None], gn, g)
        fo = f
        f = np.where(acc, fn, f)
        # fresh rows: initialise optimiser state
        fr_ok = fresh & acc
        m[fr_ok] = 0
        v[fr_ok] = 0
        cnt[fr_ok] = 0
        lr[fr_ok] = 0.1
        norm = acc & ~fresh
        lr[norm] = np.minimum(lr[norm] * 1.15, 1.0)
        rej = ~acc & ~fresh
        lr[rej] = np.maximum(lr[rej] * 0.5, 1e-5)
        m[rej] = g[rej]
        fresh = fresh & ~acc
        if step % 20 == 0:
            ctx.log("step", step, "t", round(ctx.elapsed(), 1),
                    "best", float(np.min(f)), "median lr", float(np.median(lr)))
        # respawn
        if step - last_respawn >= 15 and step > 30:
            fin = np.isfinite(f)
            stuck = (lr < 2e-4) & ~fresh
            order = np.argsort(f)
            nb = max(1, N // 10)
            bad = np.zeros(N, bool)
            bad[order[-nb:]] = (step % 45 == 0)
            sel = np.where(stuck | bad)[0]
            elite = order[:max(8, N // 4)]
            elite = elite[np.isfinite(f[elite])]
            if len(sel) and len(elite) >= 4:
                last_respawn = step
                for i in sel:
                    a, b, c = rng.choice(elite, 3, replace=len(elite) < 3)
                    Fm = rng.uniform(0.3, 0.9)
                    base = z[a]
                    cand = base + Fm * (z[b] - z[c])
                    mask = rng.random(z.shape[1]) < rng.uniform(0.2, 0.7)
                    new = np.where(mask, cand, z[i] if rng.random() < 0.5 else base)
                    new = new + 0.02 * rng.standard_normal(new.shape)
                    z[i] = np.clip(new, -12, 12)
                    f[i] = np.inf
                    g[i] = 0.0
                    fresh[i] = True
                    lr[i] = 0.0

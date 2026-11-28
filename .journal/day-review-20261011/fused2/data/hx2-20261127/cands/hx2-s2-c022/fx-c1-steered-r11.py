import numpy as np

def _pad64(Z):
    n = Z.shape[0]
    r = (-n) % 64
    if r:
        Z = np.concatenate([Z, Z[:r]], axis=0)
    return Z, n

def _clean(f):
    f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e6, posinf=1e6, neginf=1e6)
    return f

def search(ctx):
    rng = ctx.rng
    T = float(ctx.budget)
    X0 = np.asarray(ctx.transplant_all())
    Z0 = np.clip(np.asarray(ctx.to_z(X0), dtype=float), -12, 12)
    N = Z0.shape[0]
    # ---- screening at low fidelity
    scr = None
    try:
        Zp, n = _pad64(Z0)
        out = []
        for i in range(0, Zp.shape[0], 64):
            f, _ = ctx.eval_z_lowfi(Zp[i:i + 64], 10)
            out.append(_clean(f))
        scr = np.concatenate(out)[:n]
    except Exception:
        scr = None
    if scr is None:
        Zp, n = _pad64(Z0)
        out = []
        for i in range(0, Zp.shape[0], 64):
            f, _ = ctx.eval_z(Zp[i:i + 64])
            out.append(_clean(f))
        scr = np.concatenate(out)[:n]
    order = np.argsort(scr)
    C = 128
    top = list(order[:96])
    tier = order[96:min(N, 500)]
    if len(tier) > 0:
        k = min(32, len(tier))
        top += list(rng.choice(tier, size=k, replace=False))
    while len(top) < C:
        top.append(order[rng.integers(0, min(N, 200))])
    idx = np.array(top[:C])
    z = Z0[idx].copy()
    dim = z.shape[1]
    nt = ~np.asarray(ctx.tuning_mask, dtype=bool)
    f, g = ctx.eval_z(z)
    f = _clean(f); g = np.nan_to_num(np.asarray(g, dtype=float))
    m = np.zeros_like(z); v = np.zeros_like(z)
    scale = np.ones(C)
    fin = f[f < 900]
    L0 = float(np.percentile(fin, 75)) if len(fin) else 5.0
    L0 = min(L0, 3.0)
    Lend = -1.0
    t_start = ctx.elapsed()
    t_end = 0.85 * T
    s = 0
    final = False
    while True:
        s += 1
        now = ctx.elapsed()
        u = min(1.0, max(0.0, (now - t_start) / max(1.0, t_end - t_start)))
        if not final and u >= 1.0:
            final = True
            keep = np.argsort(f)[:64]
            z, f, g, m, v, scale = z[keep], f[keep], g[keep], m[keep], v[keep], scale[keep]
        n = z.shape[0]
        level = -np.inf if final else L0 + (Lend - L0) * u
        lr = (0.2 - 0.18 * u) if not final else 0.02
        m2, v2, d = ctx.adam(m, v, g, s)
        zn = z - (lr * scale)[:, None] * d
        if not final:
            sig = 0.15 * (1 - u)
            zn = zn + sig * rng.standard_normal((n, dim)) * nt[None, :] * scale[:, None]
        zn = np.clip(zn, -15, 15)
        fn, gn = ctx.eval_z(zn)
        fn = _clean(fn); gn = np.nan_to_num(np.asarray(gn, dtype=float))
        acc = (fn < 900) & ((fn < f) | (fn < level))
        z = np.where(acc[:, None], zn, z)
        g = np.where(acc[:, None], gn, g)
        m = np.where(acc[:, None], m2, m)
        v = np.where(acc[:, None], v2, v)
        f = np.where(acc, fn, f)
        scale = np.where(acc, np.minimum(1.0, scale * 1.1), np.maximum(0.1, scale * 0.5))
        if not final and s % 40 == 0:
            o = np.argsort(f)
            q = n // 4
            best, worst = o[:q], o[-q:]
            z[worst] = z[best]; f[worst] = f[best]; g[worst] = g[best]
            m[worst] = m[best]; v[worst] = v[best]; scale[worst] = 1.0
        if s % 50 == 0:
            ctx.log("step", s, "u", round(u, 2), "level", round(float(level), 3), "best", float(f.min()))

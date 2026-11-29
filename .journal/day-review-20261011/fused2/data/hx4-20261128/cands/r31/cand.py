import numpy as np


def _pick(Z, key, k=64):
    n = Z.shape[0]
    key = np.where(np.isfinite(key), key, 1e9)
    order = np.argsort(key, kind="stable")
    diff = Z[:, None, :] - Z[None, :, :]
    D = np.sqrt((diff ** 2).sum(-1))
    iu = np.triu_indices(n, 1)
    thr = 0.1 * float(np.median(D[iu]))
    chosen, skipped = [], []
    for i in order:
        if len(chosen) >= k:
            break
        if chosen and D[i, chosen].min() < thr:
            skipped.append(i)
        else:
            chosen.append(i)
    for i in skipped:
        if len(chosen) >= k:
            break
        chosen.append(i)
    return np.array(chosen[:k])


def explore(ctx, S):
    B = ctx.blocks
    short = ctx.budget <= 900
    n_fresh = 384 if short else 768

    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None
    full_ok = True
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        full_ok = False

    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.26, max_steps=30)
        B.cut(pool, 192)

    B.descend(pool, until=0.31, nfreq=nf)

    if nf is None or not full_ok:
        if pool.z.shape[0] > 64:
            B.cut(pool, 64)
        return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t,
                    bestlow=pool.low, use_low=nf is not None)

    rng = S.rng
    Zp = np.clip(np.asarray(pool.z, float), -14, 14)
    lowp = np.asarray(pool.low, float)
    n = Zp.shape[0]
    top = np.argsort(np.where(np.isfinite(lowp), lowp, 1e9))[:64]

    # differential-evolution children
    nc = 192
    Zc = np.empty((nc, Zp.shape[1]))
    for j in range(nc):
        a = Zp[top[rng.integers(len(top))]]
        b, c = rng.choice(n, 2, replace=False)
        F = rng.uniform(0.4, 0.9)
        mask = rng.random(Zp.shape[1]) < 0.7
        Zc[j] = a + F * mask * (Zp[b] - Zp[c])
    Zc = np.clip(Zc, -14, 14)

    Z = np.concatenate([Zp, Zc], 0)
    N = Z.shape[0]
    r = (-N) % 64
    if r:
        Z = np.concatenate([Z, Z[:r]], 0)
        N = Z.shape[0]
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    low = np.full(N, 1e9)
    s = 0

    t_end = S.T0 + 0.40 * S.total
    for _ in range(40):
        if ctx.elapsed() > t_end:
            break
        s += 1
        fs, gs = [], []
        for i in range(0, N, 64):
            f, g = ctx.eval_z_lowfi(Z[i:i + 64], 10)
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        low = np.minimum(low, f)
        m, v, dr = ctx.adam(m, v, g, s)
        Z = np.clip(Z - S.lr_now() * np.asarray(dr), -14, 14)

    # full-fidelity ranking of everything
    ff = []
    for i in range(0, N, 64):
        f, _ = ctx.eval_z(Z[i:i + 64])
        ff.append(np.asarray(f))
    full = np.concatenate(ff)
    try:
        idx = _pick(Z, full, 64)
    except Exception:
        idx = np.argsort(np.where(np.isfinite(full), full, 1e9))[:64]
    return dict(z=Z[idx], m=m[idx], v=v[idx], s=s,
                bestlow=np.minimum(low[idx], np.where(np.isfinite(full[idx]), full[idx], 1e9)),
                use_low=True)

# ===== HX4 frozen frame (not written by the agent): rep2-long setup and everything after its global stage =====
class HX4CommitDeadline(BaseException):
    pass


class HX4Setup:
    def __init__(self, ctx, T0, total, lr_now):
        self.T0, self.total, self.lr_now = T0, total, lr_now
        self.lb = np.asarray(ctx.lb, float)
        self.ub = np.asarray(ctx.ub, float)
        self.span = self.ub - self.lb
        self.tm = np.asarray(ctx.tuning_mask, bool)
        self.rng = ctx.rng
        self.eps = np.where(self.tm, 2e-7, 1e-6)
        self.lo = self.lb + self.eps * self.span
        self.hi = self.ub - self.eps * self.span
        self.rows = 64
        self.commit_max = 0.75


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    rng = ctx.rng

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    S = HX4Setup(ctx, T0, total, lr_now)
    deadline = T0 + 0.75 * total
    ez, el = ctx.eval_z, ctx.eval_z_lowfi

    def guard(fn):
        def g(*a, **k):
            if ctx.elapsed() > deadline:
                raise HX4CommitDeadline()
            return fn(*a, **k)
        return g

    ctx.eval_z, ctx.eval_z_lowfi = guard(ez), guard(el)
    try:
        st = explore(ctx, S)
    except HX4CommitDeadline:
        ctx.log("HX4 commit deadline missed at", round((ctx.elapsed() - T0) / total, 3))
        return
    finally:
        ctx.eval_z, ctx.eval_z_lowfi = ez, el

    z = np.nan_to_num(np.asarray(st["z"], float))
    n = z.shape[0]
    m = np.asarray(st["m"], float) if st.get("m") is not None else np.zeros_like(z)
    v = np.asarray(st["v"], float) if st.get("v") is not None else np.zeros_like(z)
    bestlow = np.asarray(st["bestlow"], float) if st.get("bestlow") is not None else np.full(n, 1e9)
    s = int(st.get("s", 0))
    use_low = bool(st.get("use_low", True))
    if n > 64:
        o = np.argsort(bestlow, kind="stable")[:64]
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]
    elif n < 64:
        o = np.arange(64) % n
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]
    best = np.full(z.shape[0], 1e9)
    ctx.log("HX4 commit", n, "rows at frac", round((ctx.elapsed() - T0) / total, 3), "t", round(ctx.elapsed() - T0, 1))

    def step_rows(lowfi):
        nonlocal z, m, v, s, best, bestlow
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if lowfi:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        if lowfi:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    best[:] = 1e9
    step_rows(False)
    ctx.log("cut to 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(use_low and (k % 24 != 0) and ctx.remaining() > 30.0)
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()))

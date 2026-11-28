import numpy as np


def explore(ctx, S):
    """rep2-long's global stage, verbatim: screen every deduplicated lock-snapped transplant on the 10-frequency
    grid (Adam, up to 30 steps until 30 % of the budget), cut to 192, descend (up to 60 steps until 38 %), cut to 64."""
    lo, hi, tm, lr_now = S.lo, S.hi, S.tm, S.lr_now
    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        XU = np.concatenate([XU, XU[np.arange(r) % nU]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    bestlow = np.full(z.shape[0], 1e9)   # low-fidelity running best

    use_low = True
    tc = ctx.elapsed()
    try:
        ctx.eval_z_lowfi(z[:64], 10)
        ctx.log("lowfi compile seconds", round(ctx.elapsed() - tc, 1))
    except Exception:
        use_low = False

    def step_rows(lowfi):
        nonlocal z, m, v, s, bestlow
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
        bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, bestlow
        o = np.argsort(key)[:k]
        z, m, v, bestlow = z[o], m[o], v[o], bestlow[o]

    # probe all rows
    for _ in range(30):
        if ctx.elapsed() > S.T0 + 0.30 * S.total:
            break
        step_rows(use_low)
    cut(192, bestlow)
    ctx.log("probe done", float(bestlow.min()), "t", round(ctx.elapsed() - S.T0, 1))

    for _ in range(60):
        if ctx.elapsed() > S.T0 + 0.38 * S.total:
            break
        step_rows(use_low)
    cut(64, bestlow)
    return dict(z=z, m=m, v=v, s=s, bestlow=bestlow, use_low=use_low)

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

import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    tm = S.tm
    rng = S.rng
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))
    z = np.asarray(pool.z, float).copy()
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    low = np.full(z.shape[0], 1e9)
    st = {"s": 0}

    nf = 10
    try:
        ctx.eval_z_lowfi(z[:64], 10)
    except Exception:
        nf = None

    def frac():
        return (ctx.elapsed() - S.T0) / S.total

    def step(lr, tscale):
        nonlocal z, m, v, low
        st["s"] += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if nf is not None:
                f, g = ctx.eval_z_lowfi(z[i:i + 64], 10)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        fa = np.concatenate(fs)
        f = np.where(np.isfinite(fa), fa, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        low = np.minimum(low, f)
        m, v, dr = ctx.adam(m, v, g, st["s"])
        dr = np.asarray(dr).copy()
        if tscale != 1.0:
            dr[:, tm] *= tscale
        z = np.clip(z - lr * dr, -14, 14)

    def cut(k):
        nonlocal z, m, v, low
        o = np.argsort(low, kind="stable")[:k]
        z, m, v, low = z[o], m[o], v[o], low[o]

    # phase A: successive halving on a time schedule, tunings frozen
    rungs = [0.06, 0.12, 0.18, 0.24]
    ri = 0
    while frac() < 0.30:
        step(0.1, 0.0)
        if ri < len(rungs) and frac() >= rungs[ri]:
            ri += 1
            if z.shape[0] > 192:
                cut(max(192, (z.shape[0] // 2 // 64) * 64))
    if z.shape[0] > 192:
        cut(192)

    comp = {}
    for i, key in enumerate(ctx.keys):
        comp.setdefault(str(key).split("|")[0], []).append(i)
    groups = [np.array(ix) for ix in comp.values()]

    # phase B: unfrozen descent with water-cycle respawn
    k = 0
    t_end = 0.62
    t_resp = 0.54
    while frac() < t_end:
        step(S.lr_now(), 1.0)
        k += 1
        if k % 25 == 0 and frac() < t_resp:
            n = z.shape[0]
            nb = n // 4
            o = np.argsort(low, kind="stable")
            top = o[:max(32, n // 4)]
            bad = o[-nb:]
            w = 1.0 / (1.0 + np.arange(len(top)))
            w = w / w.sum()
            for j, b in enumerate(bad):
                a = top[rng.choice(len(top), p=w)]
                if j % 2 == 0:
                    child = z[a] + 0.15 * rng.standard_normal(z.shape[1])
                else:
                    c = top[rng.choice(len(top), p=w)]
                    child = z[a].copy()
                    for gi in groups:
                        if rng.random() < 0.5:
                            child[gi] = z[c][gi]
                z[b] = np.clip(child, -14, 14)
                m[b] = m[a]
                v[b] = v[a]
                low[b] = 1e9

    # final: guarded full rerank, then 48 best + 16 most diverse
    if frac() < 0.70:
        fs = []
        for i in range(0, z.shape[0], 64):
            f, _ = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
        f = np.where(np.isfinite(np.concatenate(fs)), np.concatenate(fs), 1e9)
        low = np.minimum(low, f)
    else:
        f = low.copy()
    o = np.argsort(f, kind="stable")
    sel = list(o[:48])
    rest = [i for i in o[48:] if f[i] < 1e8]
    if rest:
        rest = np.array(rest)
        dmin = np.min(np.linalg.norm(z[rest][:, None, :] - z[sel][None, :, :], axis=2), axis=1)
        for _ in range(16):
            if len(rest) == 0:
                break
            j = int(np.argmax(dmin))
            sel.append(int(rest[j]))
            dn = np.linalg.norm(z[rest] - z[rest[j]], axis=1)
            dmin = np.minimum(dmin, dn)
            keep = np.arange(len(rest)) != j
            rest, dmin = rest[keep], dmin[keep]
    sel = np.array(sel[:64])
    return dict(z=z[sel], m=m[sel], v=v[sel], s=st["s"], bestlow=low[sel],
                use_low=nf is not None)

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

import numpy as np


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
    try:
        ctx.eval_z(pool.z[:64])
    except Exception:
        pass

    if nf is not None:
        B.race(pool, until=0.28, nfreq=10, rung_steps=50, keep=0.5,
               floor=192, lr=0.1, tuning_scale=0.0)
    else:
        B.descend(pool, until=0.24, max_steps=30)
        B.cut(pool, 192)

    B.descend(pool, until=0.33, nfreq=nf)

    ok = False
    try:
        B.rerank_full(pool, keep=192)
        ok = True
    except Exception:
        ok = False

    def frac():
        return (ctx.elapsed() - S.T0) / S.total

    Z = np.asarray(pool.z, float).copy()
    M = np.asarray(pool.m, float).copy()
    V = np.asarray(pool.v, float).copy()
    L = np.asarray(pool.low, float).copy()
    F = np.asarray(pool.full, float).copy()
    F = np.where(np.isfinite(F), F, 1e9)
    st = int(pool.t)
    n = Z.shape[0]
    tm = np.asarray(S.tm, bool)
    rng = S.rng

    if ok and nf is not None and n >= 128:
        t_round = None
        while True:
            t_start = ctx.elapsed()
            if frac() > 0.46:
                break
            if t_round is not None and frac() + t_round / S.total > 0.50:
                break
            try:
                order = np.argsort(F, kind="stable")
                par = np.concatenate([order[:64], order[:64]])
                sig = rng.choice([0.03, 0.08, 0.15], size=(128, 1))
                noise = rng.standard_normal((128, Z.shape[1]))
                noise[:, tm] *= 0.3
                Zc = np.clip(Z[par] + sig * noise, -14, 14)
                Mc, Vc = M[par].copy(), V[par].copy()
                sc = st
                for _ in range(6):
                    sc += 1
                    fs, gs = [], []
                    for i in range(0, 128, 64):
                        f, g = ctx.eval_z_lowfi(Zc[i:i + 64], 10)
                        fs.append(np.asarray(f))
                        gs.append(np.asarray(g))
                    g = np.nan_to_num(np.concatenate(gs))
                    Mc, Vc, dr = ctx.adam(Mc, Vc, g, sc)
                    Zc = np.clip(Zc - S.lr_now() * np.asarray(dr), -14, 14)
                lows, fulls = [], []
                for i in range(0, 128, 64):
                    f, _ = ctx.eval_z(Zc[i:i + 64])
                    fulls.append(np.asarray(f))
                Fc = np.concatenate(fulls)
                Fc = np.where(np.isfinite(Fc), Fc, 1e9)
                Z = np.concatenate([Z, Zc])
                M = np.concatenate([M, Mc])
                V = np.concatenate([V, Vc])
                F = np.concatenate([F, Fc])
                L = np.concatenate([L, np.minimum(Fc, np.full(128, 1e9))])
                keep = np.argsort(F, kind="stable")[:192]
                Z, M, V, F, L = Z[keep], M[keep], V[keep], F[keep], L[keep]
                st = sc
            except Exception:
                break
            t_round = ctx.elapsed() - t_start

    n = Z.shape[0]
    if n > 64:
        try:
            order = np.argsort(F, kind="stable")
            diff = Z[:, None, :] - Z[None, :, :]
            D = np.sqrt((diff ** 2).sum(-1))
            iu = np.triu_indices(n, 1)
            thr = 0.1 * float(np.median(D[iu]))
            chosen, skipped = [], []
            for i in order:
                if len(chosen) >= 64:
                    break
                if chosen and D[i, chosen].min() < thr:
                    skipped.append(i)
                else:
                    chosen.append(i)
            for i in skipped:
                if len(chosen) >= 64:
                    break
                chosen.append(i)
            idx = np.array(chosen[:64])
        except Exception:
            idx = np.argsort(F, kind="stable")[:64]
        Z, M, V, L = Z[idx], M[idx], V[idx], L[idx]

    return dict(z=Z, m=M, v=V, s=st, bestlow=L, use_low=nf is not None)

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

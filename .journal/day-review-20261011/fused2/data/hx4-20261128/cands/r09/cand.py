import numpy as np


def explore(ctx, S):
    B = ctx.blocks
    T0, total = S.T0, S.total
    n_fresh = 384 if ctx.budget <= 900 else 512
    pool = B.pool(B.starts(n_fresh=n_fresh))

    nf = 10
    try:
        ctx.eval_z_lowfi(pool.z[:64], 10)
    except Exception:
        nf = None

    if nf is None:
        B.descend(pool, until=0.30, max_steps=30)
        B.cut(pool, 192)
        B.descend(pool, until=0.38, max_steps=60)
        B.cut(pool, 64)
        return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low, use_low=False)

    # pay the full-fidelity compile early (small batch), so later full evals are fast
    try:
        ctx.eval_z(np.array(pool.z[:64], float))
    except Exception:
        pass

    B.race(pool, until=0.30, nfreq=10, rung_steps=50, keep=0.5,
           floor=128, lr=0.1, tuning_scale=0.0)
    B.descend(pool, until=0.35, nfreq=10)
    if pool.z.shape[0] > 128:
        B.cut(pool, 128)

    z = np.array(pool.z, float)
    m = np.array(pool.m, float)
    v = np.array(pool.v, float)
    s = int(pool.t)
    low = np.array(pool.low, float)
    n = z.shape[0]
    r = (-n) % 64
    if r:
        idx = np.arange(n + r) % n
        z, m, v, low = z[idx], m[idx], v[idx], low[idx]
        n = z.shape[0]

    tidx = np.where(S.tm)[0]
    rng = S.rng

    def ev(Z):
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z_lowfi(Z[i:i + 64], 10)
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9)
        g = np.nan_to_num(np.concatenate(gs))
        return f, g

    def mutate(Z):
        X = np.asarray(ctx.to_x(Z), float).copy()
        if len(tidx) == 0:
            return Z.copy()
        for i in range(X.shape[0]):
            k = int(rng.integers(1, 5))
            js = rng.choice(tidx, size=min(k, len(tidx)), replace=False)
            for j in js:
                sg = 180.0 if rng.random() < 0.5 else -180.0
                if not (S.lo[j] <= X[i, j] + sg <= S.hi[j]):
                    sg = -sg
                X[i, j] = np.clip(X[i, j] + sg, S.lo[j], S.hi[j])
        return np.clip(np.nan_to_num(np.asarray(ctx.to_z(X), float)), -14, 14)

    end = T0 + 0.52 * total
    reserve = 20.0
    round_time = 4.0
    while ctx.elapsed() + 1.3 * round_time + reserve < end:
        t0 = ctx.elapsed()
        # mutants from the better half only
        order = np.argsort(low, kind="stable")
        half = order[: n // 2]
        src = half[np.arange(n) % len(half)]
        zb = mutate(z[src])
        Z = np.concatenate([z, zb], 0)
        M = np.concatenate([m, m[src]], 0)
        V = np.concatenate([v, v[src]], 0)
        L = np.concatenate([low, np.full(n, 1e9)], 0)
        for _ in range(4):
            s += 1
            f, g = ev(Z)
            L = np.minimum(L, f)
            M, V, dr = ctx.adam(M, V, g, s)
            Z = np.clip(Z - S.lr_now() * np.asarray(dr), -14, 14)
        # mutant i replaces row src[i]'s slot i only if it beat its own parent row i? use src parent for fairness
        parent_L = L[src]
        better = L[n:] < parent_L
        # replace the row slots; mutants that win overwrite their slot, others keep the slot's own parent
        slot_L = L[:n]
        take = better & (L[n:] < slot_L)
        z = np.where(take[:, None], Z[n:], Z[:n])
        m = np.where(take[:, None], M[n:], M[:n])
        v = np.where(take[:, None], V[n:], V[:n])
        low = np.minimum(L[:n], np.where(take, L[n:], 1e9))
        round_time = max(0.5 * round_time, ctx.elapsed() - t0)

    f, _ = ctx.eval_z(z)
    f = np.where(np.isfinite(f), f, 1e9)
    o = np.argsort(f, kind="stable")[:64]
    return dict(z=z[o], m=m[o], v=v[o], s=s, bestlow=np.minimum(low[o], f[o]), use_low=True)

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

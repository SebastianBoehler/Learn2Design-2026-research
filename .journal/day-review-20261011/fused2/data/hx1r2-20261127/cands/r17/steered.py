import numpy as np


def search(ctx):
    dim = ctx.dim
    B = 64
    ZC = 14.0
    mask = np.asarray(ctx.tuning_mask, dtype=bool)
    if mask.shape != (dim,):
        mask = np.array([k == "tuning" for k in ctx.kinds], dtype=bool)
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    span = ub - lb
    eps_b = 1e-7 * span
    W = 0.05

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())), dtype=float)
    X0 = np.clip(X0, lb + eps_b, ub - eps_b)
    anchor = 180.0 * np.round(X0 / 180.0)
    sgn = np.where(anchor >= 0, 1.0, -1.0)
    anchor_c = np.clip(anchor, lb, ub)
    qlo = np.where(np.abs(anchor_c) >= 359.0, -1.0, -12.0)
    QHI = 12.0

    Z0x = np.clip(np.asarray(ctx.to_z(X0), dtype=float), -ZC, ZC)
    U0 = np.where(mask[None, :], 0.0, Z0x)
    # tuning anchors per donor
    AN = np.where(mask[None, :], anchor_c, 0.0)
    SG = sgn

    def build_x(U, AN_):
        sig = 1.0 / (1.0 + np.exp(-U))
        Xn = lb + span * sig
        q = np.clip(U, qlo, QHI)
        Xt = AN_ - SG[: len(U)] * W * np.sinh(q) if False else AN_ - sg_row(AN_) * W * np.sinh(q)
        X = np.where(mask[None, :], Xt, Xn)
        return np.clip(X, lb + eps_b, ub - eps_b), q

    def sg_row(AN_):
        return np.where(AN_ >= 0, 1.0, -1.0)

    def ev(U, AN_):
        n = len(U)
        pad = (-n) % B
        if pad:
            U = np.vstack([U, U[:pad]])
            AN_ = np.vstack([AN_, AN_[:pad]])
        X, q = build_x(U, AN_)
        f, gz = ctx.eval_x(X)
        f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e9, posinf=1e9)
        gz = np.nan_to_num(np.asarray(gz, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
        s = (X - lb) / span
        dxdz = np.maximum(span * s * (1 - s), 1e-12)
        gx = gz / dxdz
        gq = gx * (-sg_row(AN_) * W * np.cosh(q))
        gq = np.clip(gq, -1e6, 1e6)
        g = np.where(mask[None, :], gq, gz)
        return f[:n], g[:n]

    # prescreen all donors
    fs, gs = [], []
    CH = 256
    for i in range(0, len(U0), CH):
        f_, g_ = ev(U0[i:i + CH], AN[i:i + CH])
        fs.append(f_)
        gs.append(g_)
    F0 = np.concatenate(fs)
    G0 = np.vstack(gs)
    order = np.argsort(F0)
    seen = set()
    queue = []
    for i in order:
        key = round(float(F0[i]), 4)
        if key in seen and F0[i] < 1000:
            continue
        seen.add(key)
        queue.append(int(i))
    qpos = 0

    N = 64
    u = np.zeros((N, dim))
    an = np.zeros((N, dim))
    f = np.zeros(N)
    g = np.zeros((N, dim))
    for r in range(N):
        i = queue[qpos % len(queue)]
        qpos += 1
        u[r], an[r], f[r], g[r] = U0[i], AN[i], F0[i], G0[i]
    m = np.zeros((N, dim))
    v = np.zeros((N, dim))
    t = np.zeros(N)
    lr = np.full(N, 0.1)
    stall = np.zeros(N)
    b1, b2, e8 = 0.9, 0.999, 1e-8
    rng = ctx.rng
    it = 0

    def clipu(U):
        return np.where(mask[None, :], np.clip(U, qlo, QHI), np.clip(U, -ZC, ZC))

    while True:
        it += 1
        m_c = b1 * m + (1 - b1) * g
        v_c = b2 * v + (1 - b2) * g * g
        t_c = t + 1
        mh = m_c / (1 - b1 ** t_c)[:, None]
        vh = v_c / (1 - b2 ** t_c)[:, None]
        d = mh / (np.sqrt(vh) + e8)
        un = clipu(u - lr[:, None] * d)
        fn, gn = ev(un, an)
        acc = (fn < f) & (fn < 1000)
        a = acc[:, None]
        u = np.where(a, un, u)
        g = np.where(a, gn, g)
        m = np.where(a, m_c, m * 0.5)
        v = np.where(a, v_c, v)
        t = np.where(acc, t_c, t)
        f = np.where(acc, fn, f)
        lr = np.where(acc, np.minimum(lr * 1.15, 0.5), lr * 0.5)
        stall = np.where(acc, 0, stall + 1)

        dead = np.where((lr < 2e-3) | (stall >= 20))[0]
        if len(dead):
            top = np.argsort(f)[:8]
            for r in dead:
                if qpos < len(queue):
                    i = queue[qpos]
                    qpos += 1
                    u[r], an[r], f[r], g[r] = U0[i], AN[i], F0[i], G0[i]
                else:
                    s_ = int(rng.choice(top))
                    sc = np.where(mask, 0.2, 0.3)
                    uu = clipu((u[s_] + rng.normal(0, 1, dim) * sc)[None, :])[0]
                    u[r] = uu
                    an[r] = an[s_]
                    f[r] = 1e9
                    g[r] = g[s_]
                m[r] = 0
                v[r] = 0
                t[r] = 0
                lr[r] = 0.1
                stall[r] = 0
        if it % 100 == 0:
            ctx.log("it", it, "q", qpos, "best", float(np.min(f)), "t", ctx.elapsed())

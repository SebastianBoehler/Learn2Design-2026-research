import numpy as np


def search(ctx):
    dim = ctx.dim
    B = 64
    ZC = 14.0
    mask = np.asarray(ctx.tuning_mask, dtype=bool)
    if mask.shape != (dim,):
        mask = np.array([k == "tuning" for k in ctx.kinds], dtype=bool)
    free = (~mask).astype(float)

    def ev(Z):
        n = len(Z)
        pad = (-n) % B
        Z2 = np.vstack([Z, Z[:pad]]) if pad else Z
        f, g = ctx.eval_z(Z2)
        f = np.asarray(f, dtype=float)[:n]
        g = np.nan_to_num(np.asarray(g, dtype=float)[:n], nan=0.0, posinf=0.0, neginf=0.0)
        f = np.nan_to_num(f, nan=1e9, posinf=1e9)
        return f, g

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())))
    Z0 = np.clip(np.asarray(ctx.to_z(X0), dtype=float), -ZC, ZC)

    # prescreen all donors in chunks
    fs = []
    gs = []
    CH = 256
    for i in range(0, len(Z0), CH):
        f, g = ev(Z0[i:i + CH])
        fs.append(f)
        gs.append(g)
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

    N = 128
    z = np.zeros((N, dim))
    f = np.zeros(N)
    g = np.zeros((N, dim))
    for r in range(N):
        i = queue[qpos]
        qpos += 1
        z[r], f[r], g[r] = Z0[i], F0[i], G0[i]
    m = np.zeros((N, dim))
    v = np.zeros((N, dim))
    t = np.zeros(N)
    lr = np.full(N, 0.1)
    stall = np.zeros(N)
    b1, b2, eps = 0.9, 0.999, 1e-8
    rng = ctx.rng
    it = 0

    while True:
        it += 1
        m_c = b1 * m + (1 - b1) * g
        v_c = b2 * v + (1 - b2) * g * g
        t_c = t + 1
        mh = m_c / (1 - b1 ** t_c)[:, None]
        vh = v_c / (1 - b2 ** t_c)[:, None]
        d = mh / (np.sqrt(vh) + eps) * free
        zn = np.clip(z - lr[:, None] * d, -ZC, ZC)
        fn, gn = ev(zn)
        acc = (fn < f) & (fn < 1000)
        a = acc[:, None]
        z = np.where(a, zn, z)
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
                    z[r], f[r], g[r] = Z0[i], F0[i], G0[i]
                else:
                    s = int(rng.choice(top))
                    zz = z[s] + rng.normal(0, 0.3, dim) * free
                    zz = np.clip(zz, -ZC, ZC)
                    z[r] = zz
                    ff, gg = ev(np.repeat(zz[None], B, 0))
                    f[r], g[r] = ff[0], gg[0]
                m[r] = 0
                v[r] = 0
                t[r] = 0
                lr[r] = 0.1
                stall[r] = 0
        if it % 100 == 0:
            ctx.log("it", it, "q", qpos, "best", float(np.min(f)), "t", ctx.elapsed())

import numpy as np


def search(ctx):
    tm = np.asarray(ctx.tuning_mask, bool)
    free = ~tm

    def clean(f):
        f = np.nan_to_num(np.asarray(f, float), nan=1e6, posinf=1e6, neginf=1e6)
        return f

    def evalz(Z):
        n = Z.shape[0]
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, np.repeat(Z[-1:], pad, axis=0)], 0)
        fs, gs = [], []
        for i in range(0, Z.shape[0], 64):
            f, g = ctx.eval_z(Z[i:i + 64])
            fs.append(clean(f))
            gs.append(np.nan_to_num(np.asarray(g, float)))
        return np.concatenate(fs)[:n], np.concatenate(gs)[:n]

    X0 = np.asarray(ctx.resonate(np.asarray(ctx.transplant_all())))
    Z = np.asarray(ctx.to_z(X0), float)
    Z = np.clip(Z, -12, 12)
    f, _ = evalz(Z)
    order = np.argsort(f)
    Z = Z[order[:256]]
    if Z.shape[0] < 256:
        extra = Z[ctx.rng.integers(0, Z.shape[0], 256 - Z.shape[0])]
        extra = extra + ctx.rng.normal(0, 0.3, extra.shape) * free
        Z = np.concatenate([Z, extra], 0)

    t0 = ctx.elapsed()
    total = max(ctx.remaining(), 1.0)
    t1 = t0 + 0.35 * total
    t2 = t0 + 0.60 * total

    def adam_phase(Z, deadline, ntot):
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        s = 0
        bestZ = Z.copy()
        bestf = np.full(Z.shape[0], np.inf)
        while ctx.elapsed() < deadline:
            s += 1
            f, g = evalz(Z)
            imp = f < bestf
            bestf = np.where(imp, f, bestf)
            bestZ[imp] = Z[imp]
            g = g * free
            m, v, d = ctx.adam(m, v, g, s)
            Z = Z - ctx.lr(min(s, ntot), ntot) * d
            Z = np.clip(Z, -12, 12)
        return bestZ, bestf

    Z, fz = adam_phase(Z, t1, 300)
    keep = np.argsort(fz)[:128]
    Z = Z[keep]
    Z, fz = adam_phase(Z, t2, 400)
    keep = np.argsort(fz)[:64]
    Z = Z[keep].copy()

    # final phase: monotone rows, bang-bang hardening, stall-triggered release
    bestZ = Z.copy()
    bestf = np.full(64, np.inf)
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    stall = np.zeros(64, int)
    nrel = np.zeros(64, int)
    s = 0
    while True:
        s += 1
        f, g = evalz(Z)
        imp = f < bestf - 1e-6
        bestf = np.where(imp, f, bestf)
        bestZ[imp] = Z[imp]
        stall = np.where(imp, 0, stall + 1)
        mask = np.where((nrel >= 2)[:, None], 1.0, free[None, :].astype(float))
        g = g * mask
        m, v, d = ctx.adam(m, v, g, s)
        lr = 0.05
        step = d * lr
        step[:, tm] *= 0.1
        Z = Z - step
        Z = np.clip(Z, -12, 12)
        st = stall >= 25
        if st.any():
            idx = np.where(st)[0]
            for i in idx:
                Z[i] = bestZ[i]
                k = nrel[i] % 3
                if k == 0:
                    push = 0.4 * np.sign(Z[i]) * free
                    Z[i] = Z[i] + push
                elif k == 1:
                    sel = (ctx.rng.random(Z.shape[1]) < 0.3) & free
                    Z[i] = Z[i] + sel * ctx.rng.normal(0, 0.5, Z.shape[1])
                else:
                    Z[i] = Z[i] + 0.4 * np.sign(Z[i]) * free
                Z[i] = np.clip(Z[i], -12, 12)
                m[i] = 0
                v[i] = 0
                stall[i] = 0
                nrel[i] += 1

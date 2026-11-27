import numpy as np
import time


def search(ctx):
    dim = ctx.dim
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    rng = ctx.rng
    tun = np.asarray(ctx.tuning_mask, bool)

    # ---- identify readout block
    ridx = []
    for i, k in enumerate(ctx.keys):
        ks = str(k).lower()
        kind = str(ctx.kinds[i]).lower()
        role = str(ctx.roles[i]).lower() if ctx.roles[i] is not None else ""
        if tun[i]:
            continue
        if kind in ("angle", "db") or any(t in ks for t in ("homodyne", "detector", "squeez")):
            ridx.append(i)
        elif any(t in role for t in ("'h'", "'d'", "'s'", "homodyne", "detector", "squeez")) and kind not in ("mass", "length", "power"):
            ridx.append(i)
    ridx = np.array(sorted(set(ridx)), dtype=int)
    free = ~tun

    def clean(f):
        f = np.asarray(f, float)
        return np.where(np.isfinite(f), f, 1e6)

    def ev_x(X):
        n = len(X)
        pad = (-n) % 64
        if pad:
            X = np.vstack([X, np.repeat(X[-1:], pad, axis=0)])
        f, g = ctx.eval_x(X)
        return clean(f)[:n], np.asarray(g)[:n]

    def ev_merit(X):
        out = []
        for s in range(0, len(X), 64):
            f, _ = ev_x(X[s:s + 64])
            out.append(f)
        return np.concatenate(out)

    # ---- phase 1: resonant transplants
    X0 = np.asarray(ctx.transplant_all(), float)
    X0 = np.clip(np.asarray(ctx.resonate(X0)), lb, ub)
    f0 = ev_merit(X0)
    order = np.argsort(f0)
    X0, f0 = X0[order], f0[order]
    ctx.log("phase1 best", f0[0], "n", len(f0), "readout dims", len(ridx))

    nb = 16
    B = X0[:nb].copy()
    fB = f0[:nb].copy()

    # donor readout pool: from the best 128 screened designs
    donors = X0[:128][:, ridx] if len(ridx) else None

    # ---- phase 2: readout block search
    if len(ridx):
        t_end = ctx.elapsed() + 90.0
        rd = 0
        while ctx.elapsed() < t_end and ctx.remaining() > 400:
            rd += 1
            V = np.repeat(B[:, None, :], 64, axis=1)  # nb,64,dim
            for b in range(nb):
                for j in range(1, 64):
                    mode = rng.integers(3)
                    p = rng.choice([0.1, 0.3, 0.6, 1.0])
                    sel = rng.random(len(ridx)) < p
                    if not sel.any():
                        sel[rng.integers(len(ridx))] = True
                    ii = ridx[sel]
                    if mode == 0:
                        d = donors[rng.integers(len(donors))][sel]
                    elif mode == 1:
                        d = lb[ii] + (ub[ii] - lb[ii]) * rng.random(len(ii))
                    else:
                        d = V[b, j, ii] + 0.1 * (ub[ii] - lb[ii]) * rng.standard_normal(len(ii))
                    V[b, j, ii] = np.clip(d, lb[ii], ub[ii])
            fv = ev_merit(V.reshape(-1, dim)).reshape(nb, 64)
            for b in range(nb):
                j = int(np.argmin(fv[b]))
                if fv[b, j] < fB[b]:
                    fB[b] = fv[b, j]
                    B[b] = V[b, j]
            ctx.log("round", rd, "best readout-refined", fB.min())

    # ---- phase 3: population = refined bases + next best screened designs
    P = np.vstack([B, X0[nb:nb + 48]])
    Z = ctx.to_z(P)
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    s = 0
    total = 1500
    ro_mask = np.zeros(dim, bool)
    ro_mask[ridx] = True

    def step(Z, m, v, s):
        s += 1
        f, g = ctx.eval_z(Z)
        g = np.nan_to_num(np.asarray(g, float))
        g[:, tun] = 0.0
        m, v, d = ctx.adam(m, v, g, s)
        Z = Z - ctx.lr(min(s, total), total) * d
        return Z, m, v, s, clean(f)

    # halving: 64 -> keep 16 after 150 steps
    for _ in range(150):
        Z, m, v, s, f = step(Z, m, v, s)
    keep = np.argsort(f)[:16]
    Zk = Z[keep]
    # 4 copies, perturbed in free non-tuning coordinates
    Z = np.repeat(Zk, 4, axis=0)
    noise = 0.05 * rng.standard_normal(Z.shape)
    noise[:16] = 0.0
    noise[:, tun] = 0.0
    Z = Z + noise
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    s0 = s
    while True:
        Z, m, v, s, f = step(Z, m, v, s)
        if (s - s0) % 400 == 0:
            ctx.log("step", s, "min f", f.min(), "best", ctx.best()[0])
            # restart worst quarter from best rows with noise, reset their moments
            o = np.argsort(f)
            bad = o[48:]
            good = o[:16]
            Z[bad] = Z[good[rng.integers(16, size=len(bad))]]
            nz = 0.1 * rng.standard_normal((len(bad), dim))
            nz[:, tun] = 0.0
            Z[bad] += nz
            m[bad] = 0.0
            v[bad] = 0.0

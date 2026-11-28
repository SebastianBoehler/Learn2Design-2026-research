import numpy as np
import re


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    dim = ctx.dim
    kinds = list(ctx.kinds)
    roles = list(ctx.roles)
    budget = float(ctx.budget)

    ang = [i for i, k in enumerate(kinds) if str(k) == "angle"]
    pat = re.compile(r"\b[DH]\d*\b|'[DH]\d*'")
    ro = [i for i in range(dim) if roles[i] is not None and pat.search(str(roles[i]))]
    ro_ang = [i for i in ang if i in set(ro)]
    sweep_keys = ro_ang if ro_ang else ang
    sweep_keys = list(sweep_keys)

    mult = np.ones(dim)
    for i in np.where(np.asarray(ctx.tuning_mask, bool))[0]:
        mult[i] = 0.15

    def ev(Z, nf=None):
        Z = np.asarray(Z, float)
        n = Z.shape[0]
        pad = (-n) % 64
        if pad:
            Z = np.concatenate([Z, np.repeat(Z[-1:], pad, 0)], 0)
        Ms, Gs = [], []
        for a in range(0, Z.shape[0], 64):
            zc = Z[a:a + 64]
            if nf is None:
                m, g = ctx.eval_z(zc)
            else:
                m, g = ctx.eval_z_lowfi(zc, nf)
            Ms.append(np.asarray(m))
            Gs.append(np.asarray(g))
        M = np.nan_to_num(np.concatenate(Ms)[:n], nan=1e6, posinf=1e6, neginf=1e6)
        G = np.nan_to_num(np.concatenate(Gs)[:n])
        return M, G

    def tz(X):
        return np.clip(np.asarray(ctx.to_z(X), float), -14, 14)

    def tx(Z):
        return np.asarray(ctx.to_x(Z), float)

    # ---- stage 1: readout phase sweep on all transplants (low fidelity)
    X0 = np.asarray(ctx.transplant_all(), float)
    N = len(X0)
    if sweep_keys:
        shifts = [0.0] + [d for d in (-135, -90, -45, -20, 20, 45, 90, 135)]
    else:
        shifts = [0.0]
    best_m = np.full(N, np.inf)
    best_X = X0.copy()
    for d in shifts:
        Xv = X0.copy()
        if d != 0.0:
            Xv[:, sweep_keys] = np.clip(Xv[:, sweep_keys] + d,
                                        lb[sweep_keys], ub[sweep_keys])
        M, _ = ev(tz(Xv), 10)
        better = M < best_m
        best_m[better] = M[better]
        best_X[better] = Xv[better]
    order = np.argsort(best_m)
    keep = order[:512]
    z = tz(best_X[keep])

    def adam_stage(z, nf, steps, deadline):
        m = np.zeros_like(z)
        v = np.zeros_like(z)
        s = 0
        last = None
        while s < steps and ctx.elapsed() < deadline:
            s += 1
            f, g = ev(z, nf)
            last = f
            m, v, d = ctx.adam(m, v, g, s)
            z = z - ctx.lr(s, steps) * d * mult
            z = np.clip(z, -14, 14)
        f, _ = ev(z, nf)
        return z, f

    # ---- stage 2: halving through fidelities
    z, f = adam_stage(z, 10, 100, 0.50 * budget)
    idx = np.argsort(f)[:128]
    z = z[idx]
    z, f = adam_stage(z, 25, 200, 0.68 * budget)
    idx = np.argsort(f)[:64]
    z = z[idx]

    # ---- stage 3: full fidelity Adam with incumbent readout sweeps
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    total = 1500
    key_ptr = 0
    while True:
        s += 1
        f, g = ev(z)
        m, v, d = ctx.adam(m, v, g, s)
        z = np.clip(z - ctx.lr(min(s, total), total) * d * mult, -14, 14)
        if sweep_keys and s % 40 == 0:
            j = int(np.argmin(f))
            xb = tx(z[j:j + 1])[0]
            k = sweep_keys[key_ptr % len(sweep_keys)]
            key_ptr += 1
            vals = np.linspace(lb[k], ub[k], 64)
            Xs = np.repeat(xb[None, :], 64, 0)
            Xs[:, k] = vals
            Ms, _ = ev(tz(Xs))
            a = int(np.argmin(Ms))
            if Ms[a] < f[j]:
                zn = tz(Xs[a:a + 1])[0]
                z[j] = zn
                m[j] = 0
                v[j] = 0

import numpy as np


def search(ctx):
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    tm = np.asarray(ctx.tuning_mask, bool)

    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb, ub)
    Z_all = np.asarray(ctx.to_z(X), float)
    n = Z_all.shape[0]
    pad = (-n) % 64
    if pad:
        Z_all = np.concatenate([Z_all, Z_all[:pad]], axis=0)

    def ev(Z, mask_tuning):
        fs, gs = [], []
        for i in range(0, Z.shape[0], 256):
            f, g = ctx.eval_z(Z[i:i + 256])
            fs.append(np.asarray(f, float))
            gs.append(np.asarray(g, float))
        f = np.nan_to_num(np.concatenate(fs), nan=1e9, posinf=1e9, neginf=1e9)
        g = np.nan_to_num(np.concatenate(gs), nan=0.0, posinf=0.0, neginf=0.0)
        if mask_tuning:
            g[:, tm] = 0.0
        return f, g

    # raw screen of all transplants
    f, _ = ev(Z_all, False)
    order = np.argsort(f)

    def take(Z, f, k, M=None, V=None):
        k = min(k, Z.shape[0])
        k = max(64, (k // 64) * 64)
        idx = np.argsort(f)[:k]
        if len(idx) < k:
            idx = np.resize(idx, k)
        out = [Z[idx]]
        out.append(M[idx] if M is not None else np.zeros_like(Z[idx]))
        out.append(V[idx] if V is not None else np.zeros_like(Z[idx]))
        return out

    Z, M, V = take(Z_all[order], f[order], 512)
    t0 = ctx.elapsed()
    T = max(ctx.remaining(), 1.0)
    phase = 0
    sizes = {1: 128, 2: 64}
    s = 0
    f_last = None
    while True:
        frac = (ctx.elapsed() - t0) / T
        ph = 0 if frac < 0.35 else (1 if frac < 0.7 else 2)
        if ph != phase and f_last is not None:
            if ph in sizes:
                Z, M, V = take(Z, f_last, sizes[ph], M, V)
            phase = ph
        s += 1
        f, g = ev(Z, ph == 0)
        f_last = f
        M, V, d = ctx.adam(M, V, g, s)
        lr = ctx.lr(int(min(frac, 1.0) * 1000), 1000)
        if ph == 1:
            lr = lr * 0.5
        elif ph == 2:
            lr = lr * 0.3
        Z = Z - lr * d

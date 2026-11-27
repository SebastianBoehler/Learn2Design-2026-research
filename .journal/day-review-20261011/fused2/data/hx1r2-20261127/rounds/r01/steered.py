import numpy as np


def search(ctx):
    dim = ctx.dim
    tm = np.asarray(ctx.tuning_mask, dtype=bool)
    lb = np.asarray(ctx.lb, dtype=float)
    ub = np.asarray(ctx.ub, dtype=float)
    rng = ctx.rng

    def snap(X):
        X = np.array(X, dtype=float)
        S = 180.0 * np.round(X / 180.0)
        S = np.clip(S, lb, ub)
        X[:, tm] = S[:, tm]
        return X

    def pad(X):
        n = X.shape[0]
        m = (-n) % 64
        if m:
            X = np.concatenate([X, np.repeat(X[-1:], m, axis=0)], axis=0)
        return X, n

    def ev_x(X, grads=True):
        X, n = pad(X)
        f, g = ctx.eval_x(X)
        return np.asarray(f)[:n], np.asarray(g)[:n]

    def clean(f):
        f = np.array(f, dtype=float)
        f[~np.isfinite(f)] = 1e9
        return f

    # ---- stage 0: snapped and resonated transplants
    A = np.asarray(ctx.transplant_all(), dtype=float)
    A = np.clip(A, lb, ub)
    A1 = snap(A)
    A2 = np.asarray(ctx.resonate(A), dtype=float)
    X0 = np.concatenate([A1, A2], axis=0)
    fs = []
    CH = 512
    for i in range(0, X0.shape[0], CH):
        f, _ = ev_x(X0[i:i + CH])
        fs.append(clean(f))
    f0 = np.concatenate(fs)
    order = np.argsort(f0)
    keep = []
    seen = set()
    for i in order:
        key = round(float(f0[i]), 6)
        if key in seen:
            continue
        seen.add(key)
        keep.append(i)
        if len(keep) >= 256:
            break
    X = X0[keep]
    while X.shape[0] % 64:
        X = np.concatenate([X, X[:1]], axis=0)
    ctx.log("stage0 best", float(f0[order[0]]), "pop", X.shape[0])

    R = X.copy()  # held tunings (only tm columns used)
    Z = np.asarray(ctx.to_z(X), dtype=float)
    M = np.zeros_like(Z)
    V = np.zeros_like(Z)
    T0 = max(ctx.remaining(), 1.0)
    step = 0
    fcur = np.full(Z.shape[0], 1e9)

    def take(n):
        nonlocal Z, M, V, R, fcur
        idx = np.argsort(fcur)[:n]
        Z, M, V, R, fcur = Z[idx], M[idx], V[idx], R[idx], fcur[idx]

    def mutate_bottom(nbad_x, nbad_h):
        nonlocal Z, M, V, R, fcur
        n = Z.shape[0]
        order = np.argsort(fcur)
        top = order[:max(8, n // 4)]
        bad = order[::-1]
        tun_idx = np.where(tm)[0]
        j = 0
        for _ in range(nbad_x):
            r = bad[j]; j += 1
            a, b = rng.choice(top, 2)
            Z[r] = Z[b]
            R[r] = R[a]
            M[r] = 0; V[r] = 0
        for _ in range(nbad_h):
            r = bad[j]; j += 1
            a = rng.choice(top)
            Z[r] = Z[a]
            R[r] = R[a]
            k = int(rng.integers(1, 4))
            for t in rng.choice(tun_idx, size=min(k, len(tun_idx)), replace=False):
                cands = np.arange(np.ceil(lb[t] / 180.0), np.floor(ub[t] / 180.0) + 1) * 180.0
                if len(cands):
                    R[r, t] = rng.choice(cands)
            M[r] = 0; V[r] = 0

    stage = 1
    while True:
        rem = ctx.remaining()
        frac = 1.0 - rem / T0
        if stage == 1 and frac > 0.28:
            take(128); stage = 2
        elif stage == 2 and frac > 0.55:
            take(64); stage = 3
        Xb = np.asarray(ctx.to_x(Z), dtype=float)
        Xb[:, tm] = R[:, tm]
        f, g = ev_x(Xb)
        fcur = clean(f)
        g = np.nan_to_num(np.asarray(g, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
        step += 1
        M, V, d = ctx.adam(M, V, g, step)
        d = np.nan_to_num(np.asarray(d, dtype=float))
        d[:, tm] = 0.0  # lock held: tunings never move under Adam
        lr = 0.2 - 0.18 * min(1.0, max(0.0, frac))
        Z = Z - lr * d
        if stage == 3 and step % 60 == 0:
            mutate_bottom(12, 12)
        if step % 50 == 0:
            ctx.log("step", step, "stage", stage, "best", float(fcur.min()))

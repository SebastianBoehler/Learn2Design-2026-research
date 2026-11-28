import numpy as np


def _pad(Z):
    n = Z.shape[0]
    r = (-n) % 64
    if r:
        Z = np.concatenate([Z, Z[np.arange(r) % n]], axis=0)
    return Z


def _key(f):
    f = np.nan_to_num(np.asarray(f, dtype=float), nan=1e9, posinf=1e9, neginf=1e9)
    return np.where(f >= 1000.0, 1e6 + f, f)


def _adam_rounds(ctx, Z, steps, fn, deadline_remaining=None):
    m = np.zeros_like(Z)
    v = np.zeros_like(Z)
    for s in range(1, steps + 1):
        if deadline_remaining is not None and ctx.remaining() < deadline_remaining:
            break
        f, g = fn(Z)
        g = np.nan_to_num(np.asarray(g), nan=0.0, posinf=0.0, neginf=0.0)
        m, v, d = ctx.adam(m, v, g, s)
        Z = Z - ctx.lr(s, steps) * d
    return Z


def search(ctx):
    X = np.asarray(ctx.transplant_all())
    Z = _pad(ctx.to_z(X))
    # full-fidelity baseline screen (also registers the raw transplants with the harness)
    f_full, _ = ctx.eval_z(Z)
    order = np.argsort(_key(f_full))

    use_lowfi = ctx.remaining() > 420
    NF = 10
    if use_lowfi:
        try:
            fl, _ = ctx.eval_z_lowfi(Z, NF)  # builds + compiles the coarse engine
            # candidate pool: union of best by lowfi and best by full
            kl = np.argsort(_key(fl))
            take = []
            seen = set()
            for i in list(kl[:768]) + list(order[:256]):
                if int(i) not in seen:
                    seen.add(int(i))
                    take.append(int(i))
                if len(take) >= 1024:
                    break
            S = _pad(Z[np.array(take)])[:1024] if len(take) >= 1024 else _pad(Z[np.array(take)])
            R0 = ctx.remaining()
            lf = lambda z: ctx.eval_z_lowfi(z, NF)
            stop_at = R0 * 0.55  # leave ~55% of the post-compile budget for full fidelity
            for steps, keep in ((60, 512), (120, 256), (240, 128)):
                if ctx.remaining() < stop_at:
                    break
                S = _adam_rounds(ctx, S, steps, lf, deadline_remaining=stop_at)
                f_l, _ = lf(S)
                idx = np.argsort(_key(f_l))[:keep]
                S = S[idx]
            # re-rank on the true objective
            if S.shape[0] % 64:
                S = _pad(S)
            f_s, _ = ctx.eval_z(S)
            idx = np.argsort(_key(f_s))
            keep = min(128, (S.shape[0] // 64) * 64)
            Z = S[idx[:keep]]
        except Exception as e:
            ctx.log("lowfi stage failed", repr(e))
            Z = Z[order[:256]]
    else:
        Z = Z[order[:256]]

    Z = _pad(Z)
    # full-fidelity refinement: 128 rows, then 64 after half of the remaining time
    R1 = ctx.remaining()
    full = lambda z: ctx.eval_z(z)
    while True:
        total = 600
        m = np.zeros_like(Z)
        v = np.zeros_like(Z)
        halved = False
        for s in range(1, total + 1):
            f, g = full(Z)
            g = np.nan_to_num(np.asarray(g), nan=0.0, posinf=0.0, neginf=0.0)
            m, v, d = ctx.adam(m, v, g, s)
            Z = Z - ctx.lr(s, total) * d
            if (not halved) and Z.shape[0] > 64 and ctx.remaining() < 0.5 * R1:
                idx = np.argsort(_key(f))[:64]
                Z, m, v = Z[idx], m[idx], v[idx]
                halved = True

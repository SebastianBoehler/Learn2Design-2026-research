import numpy as np

# FL1 arm L4 (docs/research/2026-11-28-fl1-protocol.md): rep2-long (c4e591e3) with a frequency ladder tied to its
# cuts. Probe on all rows at 5 frequencies; after the cut to 192 rows, 10; after the cut to 64 rows, 25 with a
# scored 50-frequency step every CHECK_K-th step. Everything else is rep2-long's.
PROBE_NF, MID_NF, FINAL_NF = 5, 10, 25
CHECK_K = 10  # scored-check share of final-phase compute as rep2-long's: 1/(1+23*0.20) = 1/(1+(K-1)*0.51)


def final_nf(k, use_low, remaining):
    """Grid for final-phase step k (1-based): FINAL_NF, or None (full, scored) every CHECK_K-th step and at the end."""
    return FINAL_NF if use_low and (k % CHECK_K != 0) and remaining > 30.0 else None


def search(ctx):
    T0 = ctx.elapsed()
    total = max(ctx.remaining(), 60.0)
    lb = np.asarray(ctx.lb, float)
    ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    rng = ctx.rng
    eps = np.where(tm, 2e-7, 1e-6)
    lo = lb + eps * span
    hi = ub - eps * span

    X0 = np.asarray(ctx.transplant_all(), float).copy()
    N0 = X0.shape[0]
    d = np.abs(X0 - 180.0 * np.round(X0 / 180.0))
    sn = tm[None, :] & (d < 0.3)
    X0[sn] = 180.0 * np.round(X0[sn] / 180.0)
    X0 = np.clip(X0, lo, hi)

    seen, keep = set(), []
    for i in range(N0):
        k = np.round(X0[i], 3).tobytes()
        if k in seen:
            continue
        seen.add(k)
        keep.append(i)
    XU = X0[np.array(keep)]
    nU = XU.shape[0]
    r = (-nU) % 64
    if r:
        XU = np.concatenate([XU, XU[np.arange(r) % nU]], 0)

    z = np.nan_to_num(np.asarray(ctx.to_z(XU), float))
    m = np.zeros_like(z)
    v = np.zeros_like(z)
    s = 0
    best = np.full(z.shape[0], 1e9)      # full-fidelity running best
    bestlow = np.full(z.shape[0], 1e9)   # running best on the current low-fidelity grid

    use_low = True
    compiled = set()

    def lowfi(zz, nf):
        if nf not in compiled:
            tc = ctx.elapsed()
            out = ctx.eval_z_lowfi(zz, nf)
            compiled.add(nf)
            ctx.log("lowfi", nf, "compile seconds", round(ctx.elapsed() - tc, 1))
            return out
        return ctx.eval_z_lowfi(zz, nf)

    try:
        lowfi(z[:64], PROBE_NF)
    except Exception:
        use_low = False

    def lr_now():
        f = min(1.0, (ctx.elapsed() - T0) / total)
        return 0.2 * (1 - f) + 0.02 * f

    def step_rows(nf):
        """One Adam step of every row on grid nf (None: full fidelity, scored)."""
        nonlocal z, m, v, s, best, bestlow
        s += 1
        fs, gs = [], []
        for i in range(0, z.shape[0], 64):
            if nf is not None:
                f, g = lowfi(z[i:i + 64], nf)
            else:
                f, g = ctx.eval_z(z[i:i + 64])
            fs.append(np.asarray(f))
            gs.append(np.asarray(g))
        f = np.concatenate(fs)
        f = np.where(np.isfinite(f), f, 1e9)
        g = np.nan_to_num(np.concatenate(gs))
        if nf is not None:
            bestlow = np.minimum(bestlow, f)
        else:
            best = np.minimum(best, f)
            bestlow = np.minimum(bestlow, f)
        m, v, dr = ctx.adam(m, v, g, s)
        z = z - lr_now() * np.asarray(dr)
        return f

    def cut(k, key):
        nonlocal z, m, v, best, bestlow
        o = np.argsort(key)[:k]
        z, m, v, best, bestlow = z[o], m[o], v[o], best[o], bestlow[o]

    # probe all rows at PROBE_NF
    for _ in range(30):
        if ctx.elapsed() > T0 + 0.30 * total:
            break
        step_rows(PROBE_NF if use_low else None)
    cut(192, bestlow)
    ctx.log("probe done", float(bestlow.min()), "t", round(ctx.elapsed() - T0, 1))
    bestlow[:] = 1e9  # the next cut ranks on the MID_NF grid only

    for _ in range(60):
        if ctx.elapsed() > T0 + 0.38 * total:
            break
        step_rows(MID_NF if use_low else None)
    cut(64, bestlow)
    best[:] = 1e9
    step_rows(None)
    ctx.log("cut to 64, full merit", float(best.min()), "t", round(ctx.elapsed() - T0, 1))

    last = ctx.elapsed()
    k = 0
    while True:
        k += 1
        step_rows(final_nf(k, use_low, ctx.remaining()))
        if ctx.elapsed() - last > 100.0 and ctx.remaining() > 60.0:
            last = ctx.elapsed()
            o = np.argsort(best)
            tp, bad = o[:16], o[-16:]
            z[bad] = z[tp] + 0.1 * rng.standard_normal((16, z.shape[1]))
            m[bad] = 0.0
            v[bad] = 0.0
            best[bad] = 1e9
            bestlow[bad] = 1e9
            ctx.log("refresh", float(best.min()), "k", k)

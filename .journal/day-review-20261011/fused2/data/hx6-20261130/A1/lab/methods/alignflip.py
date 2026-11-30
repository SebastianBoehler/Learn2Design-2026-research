"""i006 alignflip: i005 aligned race starts + i002 lock-flip nursery in the low-fi polish window.

Both parents act before BASE's ~280-s full-fi re-rank through independent mechanisms: i005 chooses the 1024 race
starts by transplant alignment (fewest imputed keys) from lib + HX5 train donors (300 s d -0.061); i002 spawns
+-90-deg tuning-flipped children of the top-64 rows after the 128-survivor cut and raises them in an ALPS nursery
(300 s d -0.044, valley changes leaning deeper). Start choice is i005's code unchanged; the polish window is i002's
code unchanged, with provenance tags carried (flipped kids inherit the parent tag + 10). Everything else is BASE.
"""
import numpy as np

NKID, AGE, SHIFT = 64, 2, 90.0


def flip_children(Z, n, ctx, rng):
    """n children of the first n rows of Z (ranked best first) with 1-2 tunings shifted by +-SHIFT degrees."""
    tm = np.flatnonzero(np.asarray(ctx.tuning_mask, bool))
    P = Z[np.arange(n) % Z.shape[0]].copy()
    if tm.size == 0:
        return P
    X = np.asarray(ctx.to_x(P), float)
    lo, hi = float(np.min(ctx.lb[tm])), float(np.max(ctx.ub[tm]))
    for i in range(n):
        k = 1 if rng.random() < 0.6 or tm.size < 2 else 2
        for j in rng.choice(tm, size=k, replace=False):
            x = X[i, j] + SHIFT * (1.0 if rng.random() < 0.5 else -1.0)
            if x > hi:
                x -= 360.0
            if x < lo:
                x += 360.0
            X[i, j] = x
    span = ctx.ub - ctx.lb
    X = np.clip(X, ctx.lb + 1e-6 * span, ctx.ub - 1e-6 * span)
    return np.clip(np.nan_to_num(np.asarray(ctx.to_z(X), float)), -14, 14)


NSTART = 1024
TAG_SELF, TAG_FRESH, TAG_LIB, TAG_TRAIN = 0, 1, 2, 3


def prepare(train):
    out = []
    for e in train:
        kv = e["kv"]
        kv = dict(kv) if not isinstance(kv, dict) else kv
        out.append(dict(kv=kv, topology=e.get("topology"), loss=float(e.get("loss", 0.0)), kind=e.get("kind")))
    return out


def choose_starts(ctx, X_all, rng):
    """Rows of X_all (library transplants then fresh rows) plus train transplants -> (X, tags) with NSTART rows."""
    lib = list(ctx.library)
    nlib = len(lib)
    keys = set(ctx.keys)
    tgt = ctx.topology
    seen = {(e.get("topology"), round(float(e.get("loss", 0.0)), 5)) for e in lib}
    train = [e for e in (ctx.prepared or []) if (e["topology"], round(e["loss"], 5)) not in seen]
    rate = min(1.0, NSTART / max(1, X_all.shape[0]))  # BASE's random inclusion rate
    self_idx = [i for i, e in enumerate(lib) if e.get("topology") == tgt]
    fresh_idx = list(range(nlib, X_all.shape[0]))
    keep_self = [i for i in self_idx if rng.random() < rate]
    keep_fresh = [i for i in fresh_idx if rng.random() < rate]
    cand = []  # (missing keys, donor loss, source, index)
    for i, e in enumerate(lib):
        if e.get("topology") != tgt:
            cand.append((len(keys - set(e["kv"])), float(e.get("loss", 0.0)), TAG_LIB, i))
    for j, e in enumerate(train):
        cand.append((len(keys - set(e["kv"])), e["loss"], TAG_TRAIN, j))
    cand.sort(key=lambda c: (c[0], c[1]))
    nfill = max(0, NSTART - len(keep_self) - len(keep_fresh))
    pick = cand[:nfill]
    rows, tags = [], []
    for i in keep_self:
        rows.append(X_all[i]); tags.append(TAG_SELF)
    for i in keep_fresh:
        rows.append(X_all[i]); tags.append(TAG_FRESH)
    bad = 0
    for _, _, src, k in pick:
        if src == TAG_LIB:
            rows.append(X_all[k]); tags.append(TAG_LIB)
        else:
            try:
                rows.append(np.asarray(ctx.transplant(train[k]), float)); tags.append(TAG_TRAIN)
            except Exception:  # noqa: BLE001
                bad += 1
    miss = [c[0] for c in pick]
    ctx.log("aligned starts", len(rows), "self", len(keep_self), "fresh", len(keep_fresh),
            "lib", int(sum(t == TAG_LIB for t in tags)), "train", int(sum(t == TAG_TRAIN for t in tags)),
            "train avail", len(train), "missing keys picked max", max(miss) if miss else None,
            "all median", float(np.median([c[0] for c in cand])) if cand else None, "bad", bad)
    return np.asarray(rows, float), np.asarray(tags, int)


def mix(tags):
    """counts self/fresh/lib/train, then flipped kids (tag + 10) as one count."""
    return [int(np.sum(tags == t)) for t in (TAG_SELF, TAG_FRESH, TAG_LIB, TAG_TRAIN)] + [int(np.sum(tags >= 10))]


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X_all = np.asarray(ctx.transplant_all(), float)
    try:
        X, tags = choose_starts(ctx, X_all, ctx.rng)
    except Exception as e:  # noqa: BLE001  fall back to BASE's random subset
        ctx.log("aligned failed", repr(e))
        X = X_all
        if X.shape[0] > NSTART:
            X = X[ctx.rng.choice(X.shape[0], NSTART, replace=False)]
        tags = np.full(X.shape[0], -1)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.nan_to_num(np.clip(np.asarray(ctx.to_z(X), float), -14, 14))

    def pad(A, T):
        r = (-A.shape[0]) % 64
        if r:
            j = ctx.rng.integers(0, A.shape[0], r)
            A = np.concatenate([A, A[j]], 0); T = np.concatenate([T, T[j]])
        return A, T
    Z, tags = pad(Z, tags)

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr):
        m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            best = np.minimum(best, f)
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best

    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)  # builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool, ptag = Z, tags
        while pool.shape[0] > 128 and ctx.elapsed() < t_switch:
            z, best = race(pool, 50, FID, True, 0.1)
            o = np.argsort(best)[:max(128, pool.shape[0] // 2)]
            pool, ptag = z[o], ptag[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)), "mix self/fresh/lib/train", mix(ptag),
                    "top8", mix(ptag[:8]))
        npool = pool.shape[0]
        nurs = np.zeros((0, pool.shape[1])); age = np.zeros(0, int); ntag = np.zeros(0, int)
        gen = 0
        while ctx.elapsed() < t_switch - 15 and npool >= 64:
            if nurs.shape[0] < NKID:
                try:
                    k = NKID - nurs.shape[0]
                    kids = flip_children(pool, k, ctx, ctx.rng)
                    nurs = np.concatenate([nurs, kids], 0)
                    age = np.concatenate([age, np.zeros(kids.shape[0], int)])
                    ntag = np.concatenate([ntag, ptag[np.arange(k) % npool] % 10 + 10])
                except Exception as e:  # noqa: BLE001  fall back to BASE's polish
                    ctx.log("flip failed", repr(e))
            both = np.concatenate([pool, nurs], 0)
            z, best = race(both, 40, FID, True, 0.06)
            pool, pb = z[:npool], best[:npool]
            nurs, nb = z[npool:], best[npool:]
            age = age + 1
            ripe = age >= AGE
            cand = np.concatenate([pool, nurs[ripe]], 0)
            ctag = np.concatenate([ptag[:npool], ntag[ripe]])
            cb = np.concatenate([pb, nb[ripe]])
            o = np.argsort(cb)[:npool]
            entered = int(np.sum(o >= npool))
            pool, ptag = cand[o], ctag[o]
            nurs, age, ntag = nurs[~ripe], age[~ripe], ntag[~ripe]
            gen += 1
            ctx.log("fgen", gen, "ripe", int(ripe.sum()), "entered", entered, "best", float(cb[o[0]]),
                    "top8 kids", int(np.sum(o[:8] >= npool)), "nursery best", float(np.min(nb)) if nb.size else None)
        pool, ptag = pad(np.concatenate([pool, nurs], 0), np.concatenate([ptag, ntag]))
    else:
        pool, ptag = pad(Z[:256], tags[:256])

    # full fidelity: re-rank, then 64 survivors (BASE)
    f, _ = ev(pool, 50)
    o = np.argsort(f)[:64]
    pool = pool[o]
    ctx.log("rerank top64 mix", mix(ptag[o]), "top8", mix(ptag[o[:8]]), "best tag", int(ptag[o[0]]),
            "best", float(f[o[0]]))
    m = np.zeros_like(pool); v = np.zeros_like(pool)
    tstart = ctx.elapsed()
    dur = max(ctx.remaining(), 1.0)
    s = 0
    while True:
        s += 1
        f, g = ev(pool, 50)
        frac = min((ctx.elapsed() - tstart) / dur, 1.0)
        lr = 0.12 * (1 - frac) + 0.015
        m, v, d = ctx.adam(m, v, g, s)
        step = lr * d
        step[:, tm] *= 0.3
        pool = np.clip(pool - step, -14, 14)

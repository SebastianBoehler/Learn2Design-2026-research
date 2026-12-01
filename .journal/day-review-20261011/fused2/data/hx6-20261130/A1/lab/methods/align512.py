"""i010 align512: i005 with a sharper alignment cut -- race only the 512 best-aligned donors, no fresh rows.

Dose-response test of i005's mechanism (i007 control: the alignment rank carries the 300-s gain). Fresh rows never
reached rung 128 in i005/i009, so they are dropped; the 1024 slots shrink to 512 aligned donors (+ self rows at
BASE's rate), which skips one halving rung and gives the survivors ~2x the low-fi steps before the 280-s re-rank.

Original i005 doc follows.

i005 aligned: BASE (steered-r14) whose 1024 race starts are chosen by transplant alignment, not at random.

Starts-transfer (case-based reuse). BASE draws 1024 of the ~1870 library transplants plus fresh resonant rows at
random. A positional transplant copies every target key the donor has and imputes the rest (token median or box
midpoint); across donors the number of imputed target keys varies 2-3x (1st..90th percentile ~5..25 of ~190 keys on
the screen topologies). Imputed keys break the donor's locked structure, so a donor that needs few imputations keeps
its power route on the target. The donor pool is widened with HX5's training set seen through prepare(train): the
quarter turns of every library design (the same design mapped onto other sites) and 165 deep run-best designs x 4
turns (none of them from any scored orbit). Non-self donors are ranked by imputed-key count (ties: deeper donor loss).
Self-donors (designs from the target topology itself, present in lib-v5 for screen topologies only) and fresh rows
enter at BASE's random inclusion rate, so the screen does not reward self-donor reuse that fresh topologies lack.
Everything after the start choice is BASE; provenance is logged through the rungs and the full-fi re-rank.
"""
import numpy as np

NSTART = 1024  # BASE's start count (sets BASE's inclusion rate for self rows)
NPICK = 512   # aligned donors raced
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
    keep_fresh = []  # fresh rows never reach rung 128 (i005/i009 logs)
    cand = []  # (missing keys, donor loss, source, index)
    for i, e in enumerate(lib):
        if e.get("topology") != tgt:
            cand.append((len(keys - set(e["kv"])), float(e.get("loss", 0.0)), TAG_LIB, i))
    for j, e in enumerate(train):
        cand.append((len(keys - set(e["kv"])), e["loss"], TAG_TRAIN, j))
    cand.sort(key=lambda c: (c[0], c[1]))
    nfill = max(0, NPICK - len(keep_self) - len(keep_fresh))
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
    ctx.log("align512 starts", len(rows), "self", len(keep_self), "fresh", len(keep_fresh),
            "lib", int(sum(t == TAG_LIB for t in tags)), "train", int(sum(t == TAG_TRAIN for t in tags)),
            "train avail", len(train), "missing keys picked max", max(miss) if miss else None,
            "all median", float(np.median([c[0] for c in cand])) if cand else None, "bad", bad)
    return np.asarray(rows, float), np.asarray(tags, int)


def mix(tags):
    return [int(np.sum(tags == t)) for t in (TAG_SELF, TAG_FRESH, TAG_LIB, TAG_TRAIN)]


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
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            pool, _ = race(pool, 40, FID, True, 0.06)
        pool, ptag = pad(pool, ptag)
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

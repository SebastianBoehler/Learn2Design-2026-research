"""R20 fam1 (child of R19 reskeep256, Dec 5): reskeep256 with N_TEMPLATE of its 1,024 starts replaced by leg-chain starts.

Family (rationale, CPU evidence and the decision-changing check: lab/r2/fam1.md). The soft-side cap allows megawatt
light only inside the 4-km spaces between two mirror backs; every cell interior and every directional beamsplitter
stays below 2 kW. Our endpoints fill only legs that touch a directional beamsplitter or a laser (24 + 2 of the 26
legs above 3 MW in the ten archive bests, none of the 63 others). A chain fills the others: a laser boundary leg
followed by further 4-km legs, joined inside ordinary beamsplitter cells either straight (centre R = 0) or folded
(centre R near 1, the pair the cell's orientation reflects). Each leg is a two-mirror cavity written exactly on
resonance; an odd chain of coupled resonant legs has a mode at the carrier in which legs 1, 3, 5 are bright, so one
laser fills several legs while the links carry watts (stock carrier solve: 2-5 legs at 0.3-4 MW, links below 400 W).
What the rule does not design: the signal path. Fold centres get a 1e-6 to 3e-4 leak that is routed to a readout
boundary through transparent cells; everything else is the background's and the optimiser's.
Rule inputs: ctx.topology (cells A-D beamsplitter with orientation left/right/top/bottom, E-H directional; boundary L
laser, D/H readout), ctx.keys, ctx.lb/ub, ctx.tuning_mask, ctx.rng. Tunings: all at the +-360 deg bound; the two
mirrors of a chain leg get opposite signs so their offsets from the bound cancel. Half of the template rows write
chains onto a resonance-completed transplant (the rows reskeep256 would have used), half onto a fresh resonant row.
Without ctx.topology/ctx.keys, or with no laser facing an ordinary beamsplitter, the module is reskeep256.
"""
import re

import numpy as np

N_TEMPLATE = 256      # of the 1,024 starts
FRESH_SHARE = 0.5     # share of the template rows written onto fresh resonant rows; the rest onto donors
HARD_W = 3.5e6        # hard-side power cap
LOSS = 5e-6           # per-optic loss of the stock components
BOUNDARY = ("01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43")
OPP = dict(L="R", R="L", T="B", B="T")
MIR = dict(L="ml", T="mt", R="mr", B="mb")
CIRC_PORTS = dict(E="LTRB", G="BLTR", F="RBLT", H="TRBL")   # logical port at the physical sides L, T, R, B


def refl(ch, s):
    """Side an ordinary beamsplitter cell of type ch reflects side s to (A, B: L-T, R-B; C, D: T-R, B-L)."""
    return dict(L="T", T="L", R="B", B="R")[s] if ch in "AB" else dict(T="R", R="T", B="L", L="B")[s]


def circ_exit(ch, s):
    """Physical exit side of a directional beamsplitter for light entering through physical side s."""
    ports = CIRC_PORTS[ch]
    return "LTRB"[ports.index(dict(L="R", T="L", R="B", B="T")[ports["LTRB".index(s)]])]


def leg_of(r, c, side):
    """The space leaving cell (r, c) through side: (first name of its length key, far mirror, next cell or None)."""
    if side == "L":
        return (f"m{r}0_ml{r}1", f"m{r}0", None) if c == 1 else (f"mr1{c - 1}_ml1{c}", f"mr{r}{c - 1}", (r, c - 1))
    if side == "R":
        return (f"mr{r}3_m{r}4", f"m{r}4", None) if c == 3 else (f"mr1{c}_ml1{c + 1}", f"ml{r}{c + 1}", (r, c + 1))
    if side == "T":
        return (f"m0{c}_mt1{c}", f"m0{c}", None) if r == 1 else (f"mt{r}1_mb{r - 1}1", f"mb{r - 1}{c}", (r - 1, c))
    return (f"mb3{c}_m4{c}", f"m4{c}", None) if r == 3 else (f"mt{r + 1}1_mb{r}1", f"mt{r + 1}{c}", (r + 1, c))


def parse(topology):
    interior, _, bnd = str(topology).partition("-")
    if len(interior) != 9 or len(bnd) != 12:
        return None, None
    return ({(r, c): interior[(r - 1) * 3 + c - 1] for r in (1, 2, 3) for c in (1, 2, 3)}, dict(zip(BOUNDARY, bnd)))


def entry(pos):
    r, c = int(pos[0]), int(pos[1])
    return ((r, 1), "L") if c == 0 else ((r, 3), "R") if c == 4 else ((1, c), "T") if r == 0 else ((3, c), "B")


def walk_chain(cells, pos, rng, claimed):
    """Random chain from laser boundary pos: legs [(mirror a, mirror b, first name of the length key)] and
    links [(cell, entering side, exit side)]. Stops at a directional beamsplitter, a boundary, or a claimed element."""
    cell, side = entry(pos)
    key, far, _ = leg_of(cell[0], cell[1], side)
    legs, links, used = [(far, MIR[side] + f"{cell[0]}{cell[1]}", key)], [], {far, MIR[side] + f"{cell[0]}{cell[1]}"}
    while cells[cell] in "ABCD" and cell not in claimed and cell not in used:
        if len(legs) >= 2 and rng.random() < 0.25:
            break
        opts = [refl(cells[cell], side), OPP[side]]
        if rng.random() < 0.35:
            opts.reverse()
        step = None
        for e in opts:
            key, far, nxt = leg_of(cell[0], cell[1], e)
            near = MIR[e] + f"{cell[0]}{cell[1]}"
            if far not in used and far not in claimed and near not in claimed:
                step = (e, key, far, nxt, near)
                break
        if step is None:
            break
        e, key, far, nxt, near = step
        legs.append((near, far, key))
        links.append((cell, side, e))
        used |= {cell, near, far}
        if nxt is None:
            break
        cell, side = nxt, OPP[e]
    return legs, links, used


def route(cells, bnd, start, blocked):
    """Breadth-first path for light leaving cell start[0] through side start[1] to a D/H boundary.
    Returns [(cell, in side, out side)] hops plus the boundary position, or None."""
    queue, seen = [(start, [])], {start}
    while queue:
        (cell, side), path = queue.pop(0)
        _, far, nxt = leg_of(cell[0], cell[1], side)
        if nxt is None:
            if bnd.get(far[1:]) in ("D", "H"):
                return path, far[1:]
            continue
        if nxt in blocked:
            continue
        s_in = OPP[side]
        outs = [circ_exit(cells[nxt], s_in)] if cells[nxt] in "EFGH" else [OPP[s_in], refl(cells[nxt], s_in)]
        for o in outs:
            if (nxt, o) not in seen and len(path) < 8:
                seen.add((nxt, o))
                queue.append(((nxt, o), path + [(nxt, s_in, o)]))
    return None


def key_index(keys):
    """{(first component name in the key, property): column}; tied lengths are found by their first space."""
    idx = {}
    for i, k in enumerate(keys):
        q = re.findall(r"'([^']+)'", str(k))
        if len(q) >= 2:
            idx[(q[0], q[1])] = i
    return idx


def write_chains(x, cells, bnd, idx, lb, ub, rng, trace=None):
    """Write leg chains into bounded row x. Returns (legs written, folds, folds routed to a readout).
    trace: optional list that receives (legs, links) of every chain written (diagnostics)."""
    claimed, n_legs, n_fold, n_routed = set(), 0, 0, 0

    def put(name, prop, value):
        i = idx.get((name, prop))
        if i is not None:
            x[i] = min(max(value, lb[i]), ub[i])

    lasers = [p for p in BOUNDARY if bnd[p] == "L"]
    done = 0
    for pos in [lasers[j] for j in rng.permutation(len(lasers))]:
        if "m" + pos in claimed or (done >= 1 and rng.random() < 0.35):
            continue
        for _ in range(4):          # a few random walks; keep the first with at least three legs
            legs, links, used = walk_chain(cells, pos, rng, claimed)
            if len(legs) % 2 == 0:  # odd chains: the bound tunings then fill legs 1, 3, 5 from one laser
                legs, links = legs[:-1], links[:-1]
            if len(legs) >= 3:
                break
        if len(legs) < 3:
            continue
        used = {m for a, b, _ in legs for m in (a, b)} | {c for c, _, _ in links}
        done += 1
        claimed |= used
        if trace is not None:
            trace.append((legs, links))
        t_in, t_leg, t_end = 10.0 ** rng.uniform(-4.3, -3.3), 10.0 ** rng.uniform(-5.0, -3.4), 10.0 ** rng.uniform(-6.0, -4.5)
        for j, (a, b, key) in enumerate(legs):
            s = 1.0 if rng.random() < 0.5 else -1.0
            put(a, "reflectivity", 1.0 - (t_in if j == 0 else t_leg))
            put(b, "reflectivity", 1.0 - (t_end if j == len(legs) - 1 else t_leg))
            put(a, "tuning", 360.0 * s)
            put(b, "tuning", -360.0 * s)       # opposite sides of the bound: the leg is exactly resonant
            put(a + "sus", "mass", 200.0)
            put(b + "sus", "mass", 200.0)
            put(key, "length", 4000.0)
        if bnd.get(legs[-1][1][1:]) == "L":
            put("boundary" + legs[-1][1][1:], "power", 0.0)
        for cell, s_in, e in links:
            name = f"{cell[0]}{cell[1]}"
            fold = e != OPP[s_in]
            put("center" + name, "reflectivity", 1.0 - 10.0 ** rng.uniform(-6.0, -3.5) if fold else 0.0)
            put("center" + name + "sus", "mass", 200.0)
            if not fold:
                continue
            n_fold += 1
            for out in (OPP[s_in], OPP[e]):   # the fold's leak leaves straight through the centre
                found = route(cells, bnd, (cell, out), claimed)
                if found is None:
                    continue
                path, dpos = found
                put(MIR[out] + name, "reflectivity", 0.0)
                for pc, pin, pout in path:
                    pn = f"{pc[0]}{pc[1]}"
                    put(MIR[pin] + pn, "reflectivity", 0.0)
                    put(MIR[pout] + pn, "reflectivity", 0.0)
                    put("center" + pn, "reflectivity", 0.0 if pout == OPP[pin] else 1.0)
                    claimed.add(pc)
                put("m" + dpos, "reflectivity", 0.0)
                put("boundary" + dpos + "bhbs", "reflectivity", 0.5)
                n_routed += 1
                break
        # on-resonance gain of the bright-leg mode: one input coupler, the summed loss of the bright legs
        loss = t_in + t_end + (len(legs) + 1) * LOSS
        put("boundary" + pos, "power", rng.uniform(0.3, 0.9) * HARD_W * loss * loss / (4.0 * t_in))
        n_legs += len(legs)
    return n_legs, n_fold, n_routed


def template_starts(ctx, X_donor):
    """Rows X_donor (bounded, resonance-completed transplants) -> same number of leg-chain starts, or None."""
    try:
        (cells, bnd), idx = parse(ctx.topology), key_index(ctx.keys)
    except AttributeError:
        return None
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    if cells is None or len(idx) != lb.size or not any(
            bnd[p] == "L" and cells[entry(p)[0]] in "ABCD" for p in BOUNDARY):
        return None
    n = X_donor.shape[0]
    X = np.array(X_donor, float, copy=True)
    nf = int(round(FRESH_SHARE * n))
    X[n - nf:] = lb + (ub - lb) * ctx.rng.random((nf, lb.size))
    # fresh rows: heavy masses with a few light mirrors (deep designs carry 3-8 below 0.1 kg)
    mass = np.array([k[1] == "mass" for k in sorted(idx, key=idx.get)], bool)
    X[n - nf:, mass] = np.where(ctx.rng.random((nf, int(mass.sum()))) < 0.12, lb[mass], ub[mass])
    stats = np.array([write_chains(X[i], cells, bnd, idx, lb, ub, ctx.rng) for i in range(n)], float)
    X = np.asarray(ctx.resonate(X), float)   # every tuning to the bound, signs as written
    ctx.log("fam1 chain starts:", n, "rows,", n - nf, "on donors; mean legs, folds, routed folds per row",
            np.round(stats.mean(0), 2).tolist())
    return X


def search(ctx):
    lb = np.asarray(ctx.lb, float); ub = np.asarray(ctx.ub, float)
    span = ub - lb
    tm = np.asarray(ctx.tuning_mask, bool)
    X = np.asarray(ctx.transplant_all(), float)
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(X), float), -14, 14)
    Z = np.nan_to_num(Z)
    n = Z.shape[0]
    if n > 1024:
        idx = ctx.rng.choice(n, 1024, replace=False)   # the same draw as reskeep256
        Z = Z[idx]
    h = Z.shape[0]
    Xr = np.asarray(ctx.resonate(ctx.to_x(Z)), float)
    k = min(N_TEMPLATE, h // 2)
    T = template_starts(ctx, Xr[h - k:]) if k else None
    if T is not None:
        Xr[h - k:] = np.clip(T, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.asarray(ctx.to_z(Xr), float), -14, 14)
    ctx.log("fam1 cap:", h, "starts,", 0 if T is None else k, "leg-chain templates, rest resonance-completed")

    def pad(A):
        r = (-A.shape[0]) % 64
        if r:
            A = np.concatenate([A, A[ctx.rng.integers(0, A.shape[0], r)]], 0)
        return A
    Z = pad(Z)

    def ev(z, fid):
        if fid >= 50:
            f, g = ctx.eval_z(z)
        else:
            f, g = ctx.eval_z_lowfi(z, fid)
        f = np.nan_to_num(np.asarray(f, float), nan=1e3, posinf=1e3, neginf=1e3)
        g = np.nan_to_num(np.asarray(g, float))
        return f, g

    def race(z, steps, fid, freeze, lr, m=None, v=None):
        if m is None:
            m = np.zeros_like(z); v = np.zeros_like(z)
        best = np.full(z.shape[0], np.inf)
        bz = z.copy()
        for s in range(1, steps + 1):
            f, g = ev(z, fid)
            imp = f < best
            best = np.where(imp, f, best)
            bz[imp] = z[imp]
            if freeze:
                g = g.copy(); g[:, tm] = 0.0
            m, v, d = ctx.adam(m, v, g, s)
            step = lr * d
            if not freeze:
                step = step.copy(); step[:, tm] *= 0.3
            z = np.clip(z - step, -14, 14)
            if ctx.remaining() < 2:
                break
        return z, best, bz, m, v

    def top(z, score, k):
        return np.argsort(score)[:k]

    tag = np.zeros(Z.shape[0], bool)   # True for template rows (padding copies are not counted)
    if T is not None:
        tag[h - k:h] = True
    use_low = ctx.remaining() > 330
    FID = 10
    if use_low:
        ev(Z[:64], FID)   # first call builds the low-fidelity engine
        t_switch = ctx.elapsed() + 0.5 * ctx.remaining()
        pool = Z
        while pool.shape[0] > 256 and ctx.elapsed() < t_switch:
            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)
            o = top(z, best, max(256, pool.shape[0] // 2))
            pool, tag = z[o], tag[o]
            ctx.log("rung", pool.shape[0], float(np.min(best)), "templates kept", int(tag.sum()))
        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:
            z, best, bz, m, v = race(pool, 40, FID, True, 0.06)
            pool = z
    else:
        pool, tag = Z[:256], tag[:256]
    n_pool = pool.shape[0]
    pool = pad(pool)
    tag = np.concatenate([tag, np.zeros(pool.shape[0] - n_pool, bool)])

    # full fidelity: re-rank, then 64 survivors
    f, _ = ev(pool, 50)
    o = top(pool, f, 64)
    ctx.log("re-rank: templates among the 64:", int(tag[o].sum()), "best template",
            float(np.min(f[tag])) if tag.any() else None, "best transplant", float(np.min(f[~tag])))
    pool = pool[o]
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

"""DX1 constructive starts: embed a Voyager-like dual-recycled Michelson with arm cavities into a UIFO topology.

Port semantics (differometor): a plain beamsplitter (A-D = left/right/top/bottom orientation) transmits straight
(L<->R, T<->B) and reflects L<->T, R<->B (A, B) or T<->R, B<->L (C, D); a directional beamsplitter (E-H) routes
logical L->R, T->L, R->B, B->T through the orientation's port rotation (unit_cell `ports`).

templates(topology) finds Michelsons: a plain-BS centre cell X, an input side i reached from a laser boundary by a
path through cells (plain BS: R = 0 straight or R = 1 turn; circulators fixed), arms on the transmitted side opp(i)
and the reflected side refl(i), and the output side o = opp(refl(i)) routed to a detector or homodyne boundary.
build_x() turns one template into a bounded parameter vector: path mirrors transparent, X's input / output mirrors as
power / signal recycling mirrors, X's arm mirrors as input test masses and the next mirror outward as end test masses,
200 kg masses, 4 km spaces, the chosen laser on, the rest off. Variants randomise transmissions and 0 / 90 deg locks.

Scope (December 3 review): every mass starts at the 200 kg bound, and from there uniform lightening is uphill. Our
deep designs get +1.45 to +3.20 of loss from 3-8 mirrors below 0.1 kg, so these templates test heavy-mass starts only.
"""
from __future__ import annotations

import numpy as np

from charts import prop_of

SIDES = "LTRB"
OPP = dict(L="R", R="L", T="B", B="T")
STEP = dict(L=(0, -1), R=(0, 1), T=(-1, 0), B=(1, 0))  # leaving a cell through this side
MIR = dict(L="ml", R="mr", T="mt", B="mb")
ORI = "ABCDEFGH"
ORIENT = ["left", "right", "top", "bottom"]
PORTS = {"left": ["left", "top", "right", "bottom"], "top": ["bottom", "left", "top", "right"],
         "right": ["right", "bottom", "left", "top"], "bottom": ["top", "right", "bottom", "left"]}
LOGICAL = dict(left="L", top="T", right="R", bottom="B")
DBS_RULE = dict(L="R", T="L", R="B", B="T")


def refl(cell_char, side):
    if cell_char in "AB":
        return dict(L="T", T="L", R="B", B="R")[side]
    return dict(T="R", R="T", B="L", L="B")[side]


def dbs_exit(cell_char, side):
    """Physical exit side of a circulator for light entering through physical side `side`."""
    o = ORIENT[ORI.index(cell_char) - 4]
    phys = {LOGICAL[p]: SIDES[i] for i, p in enumerate(PORTS[o])}  # logical -> physical (mirrors L, T, R, B)
    inv = {v: k for k, v in phys.items()}
    return phys[DBS_RULE[inv[side]]]


def parse(topology, size=3):
    interior, bnd = topology.split("-")
    cells = {(r, c): interior[(r - 1) * size + (c - 1)] for r in range(1, size + 1) for c in range(1, size + 1)}
    pos = [f"0{c}" for c in range(1, size + 1)]
    for r in range(1, size + 1):
        pos += [f"{r}0", f"{r}{size + 1}"]
    pos += [f"{size + 1}{c}" for c in range(1, size + 1)]
    return cells, dict(zip(pos, bnd))


def entry_from_boundary(bpos, size=3):
    """(cell, entering side) for light leaving boundary position bpos into the grid."""
    r, c = int(bpos[0]), int(bpos[1])
    if r == 0:
        return (1, c), "T"
    if r == size + 1:
        return (size, c), "B"
    if c == 0:
        return (r, 1), "L"
    return (r, size), "R"


def walk(cells, cell, side, target, used, size=3, depth=0, blocked=frozenset()):
    """All paths from entering `cell` through `side` to `target` (cell, side) or a boundary position (str).
    `blocked` holds (cell, side) pairs a path may not pass (arm end mirrors). Yields lists of (cell, in, out)."""
    if depth > 9 or cell in used or (cell, side) in blocked:
        return
    ch = cells[cell]
    exits = [dbs_exit(ch, side)] if ch in "EFGH" else [OPP[side], refl(ch, side)]
    for ex in exits:
        if (cell, ex) in blocked:
            continue
        dr, dc = STEP[ex]
        nxt = (cell[0] + dr, cell[1] + dc)
        hop = [(cell, side, ex)]
        if not (1 <= nxt[0] <= size and 1 <= nxt[1] <= size):
            bpos = {"L": f"{cell[0]}0", "R": f"{cell[0]}{size + 1}", "T": f"0{cell[1]}", "B": f"{size + 1}{cell[1]}"}[ex]
            if bpos == target:
                yield hop
            continue
        if isinstance(target, tuple) and nxt == target[0] and OPP[ex] == target[1]:
            yield hop
            continue
        for rest in walk(cells, nxt, OPP[ex], target, used | {cell}, size, depth + 1, blocked):
            yield hop + rest


def templates(topology, size=3, limit=64):
    cells, bnd = parse(topology, size)
    lasers = [p for p, t in bnd.items() if t == "L"]
    reads = [p for p, t in bnd.items() if t in "DH"]
    out = []
    for X, ch in cells.items():
        if ch not in "ABCD":
            continue
        for i in SIDES:
            arms = (OPP[i], refl(ch, i))
            o = OPP[refl(ch, i)]
            blocked = frozenset(((X[0] + STEP[a][0], X[1] + STEP[a][1]), OPP[a]) for a in arms)
            ins = []
            for lp in lasers:
                c0, s0 = entry_from_boundary(lp, size)
                if c0 == X:
                    if s0 == i:
                        ins.append((lp, []))
                    continue
                for path in walk(cells, c0, s0, (X, i), frozenset({X}), size, 0, blocked):
                    ins.append((lp, path))
            if not ins:
                continue
            dr, dc = STEP[o]
            first = (X[0] + dr, X[1] + dc)
            outs = []
            for rp in reads:
                if not (1 <= first[0] <= size and 1 <= first[1] <= size):
                    bpos = {"L": f"{X[0]}0", "R": f"{X[0]}{size + 1}", "T": f"0{X[1]}", "B": f"{size + 1}{X[1]}"}[o]
                    if bpos == rp:
                        outs.append((rp, []))
                    continue
                for path in walk(cells, first, OPP[o], rp, frozenset({X}), size, 0, blocked):
                    outs.append((rp, path))
            for lp, pin in sorted(ins, key=lambda t: len(t[1]))[:3]:
                for rp, pout in sorted(outs, key=lambda t: len(t[1]))[:3]:
                    if {h[0] for h in pin} & {h[0] for h in pout}:
                        continue
                    out.append(dict(center=X, cell=ch, inp=i, arms=arms, out=o, laser=lp, read=rp, path_in=pin,
                                    path_out=pout, plain_path=all(cells[h[0]] in "ABCD" for h in pin + pout)))
    out.sort(key=lambda t: (not t["plain_path"], len(t["path_in"]) + len(t["path_out"])))
    return out[:limit]


def neighbour_mirror(X, side, size=3):
    """The first mirror outward from X's `side` mirror: the next cell's facing mirror, or the boundary mirror."""
    dr, dc = STEP[side]
    n = (X[0] + dr, X[1] + dc)
    if 1 <= n[0] <= size and 1 <= n[1] <= size:
        return f"{MIR[OPP[side]]}{n[0]}{n[1]}"
    return "m" + {"L": f"{X[0]}0", "R": f"{X[0]}{size + 1}", "T": f"0{X[1]}", "B": f"{size + 1}{X[1]}"}[side]


def build_x(t, pairs, lb, ub, rng):
    names = [str(p[0]) for p in pairs]
    prop = [prop_of(p) for p in pairs]
    idx = {(n, p): k for k, (n, p) in enumerate(zip(names, prop))}
    x = np.array(lb, float)
    for k, p in enumerate(prop):
        x[k] = {"mass": 200.0, "length": 4000.0, "power": 0.0, "db": 0.0, "angle": 0.0, "tuning": 0.0,
                "reflectivity": 0.0}[p]

    def setp(name, p, v):
        if (name, p) in idx:
            x[idx[(name, p)]] = v

    for k, n in enumerate(names):
        if prop[k] == "reflectivity" and n.endswith("bhbs"):
            x[k] = 0.5  # balanced-homodyne beamsplitter stays 50/50
    X, (r, c) = t["center"], t["center"]
    setp(f"center{r}{c}", "reflectivity", 0.5)
    setp(f"center{r}{c}", "tuning", float(rng.choice([0.0, 45.0, 90.0, 135.0])))
    for hop in t["path_in"] + t["path_out"]:
        (hr, hc), s_in, s_out = hop
        if f"center{hr}{hc}" in names:
            setp(f"center{hr}{hc}", "reflectivity", 0.0 if s_out == OPP[s_in] else 1.0)
    setp(f"boundary{t['laser']}", "power", 200.0)
    setp(f"{MIR[t['inp']]}{r}{c}", "reflectivity", 1 - 10 ** rng.uniform(-2.3, -1.0))   # PRM
    setp(f"{MIR[t['inp']]}{r}{c}", "tuning", float(rng.choice([0.0, 90.0])))
    setp(f"{MIR[t['out']]}{r}{c}", "reflectivity", 1 - 10 ** rng.uniform(-2.0, -0.3))   # SRM
    setp(f"{MIR[t['out']]}{r}{c}", "tuning", float(rng.choice([0.0, 90.0])))
    for a in t["arms"]:
        setp(f"{MIR[a]}{r}{c}", "reflectivity", 1 - 10 ** rng.uniform(-3.0, -1.7))       # ITM
        etm = neighbour_mirror(X, a)
        setp(etm, "reflectivity", 1 - 10 ** rng.uniform(-6.0, -4.5))                      # ETM
        setp(etm, "tuning", float(rng.choice([0.0, 90.0])))
    return np.clip(x, lb, ub)


def roles(t, size=3):
    """Mirror names by role: ETMs and PRM (lock to maximum power), then BS and SRM (lock to minimum loss)."""
    (r, c) = t["center"]
    etm = [neighbour_mirror(t["center"], a, size) for a in t["arms"]]
    return dict(etm=etm, prm=f"{MIR[t['inp']]}{r}{c}", srm=f"{MIR[t['out']]}{r}{c}", bs=f"center{r}{c}")

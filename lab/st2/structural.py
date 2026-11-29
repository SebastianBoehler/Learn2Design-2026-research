"""ST2: structural transplant of a library donor onto a target 3x3 UIFO topology.

S2fT's transplant (s2ft_base.transplant) is positional: the donor value of grid key k goes to the target's key k,
whatever component sits there in either design. Here the donor is first aligned to the target:

1. Alignment. A bijection pi from target units to donor units (cells to cells, ports to ports; 9 + 12 units) that
   maximises  #type-matched units + #grid edges kept between two matched units  (an edge (u, d, v) is kept when
   pi(v) is the d-side neighbour of pi(u) in the donor). A unit matches when the letters are equal (cell letters
   carry type and orientation, port letters the port type). Search: best-improvement swap hill climb from the
   identity and from RESTARTS seeded random permutations; ties go to fewer moved units, then to the identity start,
   so identical topologies give pi = identity. A moved unit carries its spaces when its neighbours move with it.
2. Values. Each target key k with unit role r (kl_sweep.role: property and component type; for cell mirrors the
   side, without what the side faces) takes,
   in order: (a) the donor key pi(k) (every coordinate substituted) if its donor role equals r; then
   strict: (b) the donor key k if its role equals r (positional, type-checked); (c) the median of the donor's values
   with role r; (d) the donor's pooled median of k's property (S2fT's own fill for absent keys; no unit's value);
   loose: (b') the positional value, whatever its role. Tunings filled by (c)/(d) are written at the resonance bound
   (PF0/PF1/PZ1) with the majority sign of the pooled values; tunings from (a)/(b) are copied as solved.
So in strict mode no target key receives a value that the donor solved for a component of another type.
"""
import hashlib
import re

import numpy as np

import s2ft_base as B
from kl_sweep import role

TUNING_SAT = 2e-6  # PF1's resonant tunings: +-360 * (1 - 2 * TUNING_SAT)
RESTARTS = 7
CELLS = tuple(f"{r}{c}" for r in "123" for c in "123")
PORTS = ("01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43")  # = B._BOUNDARY
UNITS = CELLS + PORTS
IDX = {u: i for i, u in enumerate(UNITS)}
DIRS = {"l": (0, -1), "r": (0, 1), "t": (-1, 0), "b": (1, 0)}
TOKEN = re.compile(r"(center|boundary|ml|mr|mt|mb|m)(\d\d)")


def _neighbour_table():
    nb = np.full((len(UNITS), 4), -1, dtype=np.int64)
    for c in CELLS:
        r0, c0 = int(c[0]), int(c[1])
        for j, (dr, dc) in enumerate(DIRS.values()):
            nb[IDX[c], j] = IDX.get(f"{r0 + dr}{c0 + dc}", -1)
    return nb


NB = _neighbour_table()
EDGES = np.array([(IDX[c], j, int(NB[IDX[c], j])) for c in CELLS for j in range(4)
                  if NB[IDX[c], j] >= 0 and (UNITS[NB[IDX[c], j]] in PORTS or j in (1, 3))])  # each edge once
SWAPS = [(a, b) for lo, hi in ((0, 9), (9, 21)) for a in range(lo, hi) for b in range(a + 1, hi)]


def unit_letters(topology):
    interior, boundary = topology.split("-")
    if len(interior) != 9 or len(boundary) != 12:
        raise ValueError(f"not a 3x3 topology: {topology!r}")
    return np.array([ord(x) for x in interior + boundary])


def scores(P, tt, dt):
    """Alignment score of each row of P (n, 21): matched units + kept edges between matched units."""
    M = tt[None, :] == dt[P]
    u, d, v = EDGES[:, 0], EDGES[:, 1], EDGES[:, 2]
    kept = NB[P[:, u], d] == P[:, v]
    return M.sum(1) + (kept & M[:, u] & M[:, v]).sum(1)


def _climb(p, tt, dt):
    cur = scores(p[None], tt, dt)[0]
    while True:
        P = np.repeat(p[None], len(SWAPS), 0)
        a, b = np.array(SWAPS).T
        rows = np.arange(len(SWAPS))
        P[rows, a], P[rows, b] = p[b], p[a]
        s = scores(P, tt, dt)
        j = int(np.argmax(s))
        if s[j] <= cur:
            return p, int(cur)
        p, cur = P[j], s[j]


def align(target, donor, restarts=RESTARTS):
    """(pi as {target coord: donor coord}, score, identity score). Deterministic in (target, donor)."""
    tt, dt = unit_letters(target), unit_letters(donor)
    seed = int.from_bytes(hashlib.sha256(f"{target}|{donor}".encode()).digest()[:8], "little")
    rng = np.random.default_rng(seed)
    ident = np.arange(len(UNITS))
    starts = [ident] + [np.concatenate([rng.permutation(9), 9 + rng.permutation(12)]) for _ in range(restarts)]
    best = None
    for k, p0 in enumerate(starts):
        p, s = _climb(p0.copy(), tt, dt)
        key = (-s, int((p != ident).sum()), k)
        if best is None or key < best[0]:
            best = (key, p, s)
    _, p, s = best
    return {UNITS[i]: UNITS[int(p[i])] for i in range(len(UNITS))}, s, int(scores(ident[None], tt, dt)[0])


def unit_role(key, topology):
    """KL1 role without what a cell mirror faces: the component a value was solved for (type, side, property)."""
    r = role(key, topology)
    return r[:4] if r is not None and r[1] == "cell-mirror" else r


def map_key(key, pi):
    return TOKEN.sub(lambda m: m.group(1) + pi.get(m.group(2), m.group(2)), key)


def _resonant(values, lb, ub):
    s = 1.0 if np.sum(np.sign(values)) >= 0 else -1.0
    return ub - (ub - lb) * TUNING_SAT if s > 0 else lb + (ub - lb) * TUNING_SAT


def structural(kv, donor, keys, target, lb, ub, strict=True, pi=None):
    """Bounded vector for `target` from donor {key: value} on topology `donor`, plus per-source key counts."""
    if pi is None:
        pi, score, ident = align(target, donor)
    else:
        score = ident = None
    droles = {k: unit_role(k, donor) for k in kv}
    by_role, by_token = {}, {}
    for k, v in kv.items():
        by_role.setdefault(droles[k], []).append(float(v))
        by_token.setdefault(B.property_token(k), []).append(float(v))
    x_pos = B.transplant(kv, keys, lb, ub)
    x, src_keys = np.empty(len(keys)), []
    n = dict(mapped=0, positional=0, role=0, fill=0)
    for i, k in enumerate(keys):
        r, tuning = unit_role(k, target), B.property_token(k) == "tuning"
        mk, sk = map_key(k, pi), None
        if r is not None and mk in kv and droles[mk] == r:
            x[i], src, sk = kv[mk], "mapped", mk
        elif not strict:
            x[i], src = x_pos[i], "positional"
        elif r is not None and k in kv and droles[k] == r:
            x[i], src, sk = kv[k], "positional", k
        elif r is not None and by_role.get(r):
            vals = by_role[r]
            x[i], src = (_resonant(vals, lb[i], ub[i]) if tuning else float(np.median(vals))), "role"
        elif by_token.get(B.property_token(k)):
            vals = by_token[B.property_token(k)]
            x[i], src = (_resonant(vals, lb[i], ub[i]) if tuning else float(np.median(vals))), "fill"
        else:
            x[i], src = 0.5 * (lb[i] + ub[i]), "fill"
        n[src] += 1
        src_keys.append(sk)
    moved = sum(1 for u, v in pi.items() if u != v)
    return np.clip(x, lb, ub), dict(n, moved=moved, score=score, identity_score=ident, src_keys=src_keys)

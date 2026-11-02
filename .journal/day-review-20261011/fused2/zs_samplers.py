"""Zero-shot start samplers for the no-donor arms (Oct 23; research only, see zero_shot.py).

All samplers return bounded designs x (rows x n) in the Objective's optimization_pairs order; the
caller maps them to the optimizer's sigmoid-logit coordinates with s2ft_base.bounded_to_z (u = (x-lb)/
(ub-lb), z = logit(clip(u, 1e-12))).

physics_x (Z3): bounds-aware marginals, no design knowledge.
  reflectivity  mixture: p 0.5 high-R (1-R log-uniform in [1e-12, 1e-1] of the range),
                p 0.25 transparent (R log-uniform in [1e-12, 1e-1]), p 0.25 uniform in bounds
  power         biased to the cap: u = U^(1/3) (density 3u^2, mean 0.75 of the range)
  length, mass  log-uniform over the bounds
  tuning, angle, db, other   uniform in bounds

structure_x (Z1): physics_x, then rules from docs/research/2026-10-20-mechanism-analysis.md
(not from stored designs). Per start, one directional-beamsplitter ("circulator", cells E-H) is the
active cell; two of its four sides become km arms and a third (if available) a light cavity:
  arm           length = upper bound; near (cell) mirror is the coupler, 1-R log-uniform [1e-3, 4e-3]
                (the 2 kW soft-side value); far mirror high-R, 1-R log-uniform [1e-12, 1e-5]; if the far
                mirror is a laser-fed boundary mirror it is a coupler too; both masses heavy
  light cavity  length log-uniform [0.1, 60] m; near mirror coupler 1-R log-uniform [6e-5, 3e-2];
                far mirror a wall, 1-R log-uniform [1e-12, 1e-11]; both masses log-uniform [10, 20] g
  lasers        power uniform in [0.9, 1.0] of the cap
  other masses  heavy, log-uniform [50, 200] kg (clipped to bounds)
Sides whose far end is a detector / homodyne boundary are never used. With probability 0.5 a second
circulator (if any) also gets an arm pair. Topologies without circulators use beamsplitter cells.
Everything not named stays at its physics_x value (tunings stay uniform).

resonant_x (H2H, Nov 2): PF1's resonly starts. NC1's power-class values (nc_sweep.starts 'power', margin 0.02), then
every tuning at +-360 deg (random sign) 2e-6 of the range inside the bound: resonant for mirrors and protected by the
sigmoid (docs/research/2026-11-02-pf1-result.md).
"""
from __future__ import annotations

import ast

import numpy as np

REFL_MIX = (0.5, 0.25, 0.25)
LOG_Q = (1e-12, 1e-1)
POWER_EXP = 1.0 / 3.0
PROPS = ("reflectivity", "tuning", "mass", "length", "power", "db", "angle")
ARM_COUPLER = (1e-3, 4e-3)
ARM_END = (1e-12, 1e-5)
LIGHT_COUPLER = (6e-5, 3e-2)
LIGHT_WALL = (1e-12, 1e-11)
LIGHT_LENGTH = (0.1, 60.0)
LIGHT_MASS = (0.01, 0.02)
HEAVY_MASS = (50.0, 200.0)
LASER_POWER = (0.9, 1.0)
SECOND_CELL_P = 0.5
_INTERIOR = tuple(f"{x}{y}" for x in "123" for y in "123")
_BOUNDARY = ("01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43")


def prop_kind(key: str) -> str:
    """Property name of a pair key ("'m01'|'tuning'" or a grouped length key)."""
    for p in PROPS:
        if f"'{p}'" in key:
            return p
    return "other"


def _loguniform(rng, lo, hi, size=None):
    return np.exp(rng.uniform(np.log(lo), np.log(hi), size))


def physics_x(rng, keys, lb, ub, rows: int) -> np.ndarray:
    lb, ub = np.asarray(lb, float), np.asarray(ub, float)
    span = ub - lb
    x = lb + span * rng.random((rows, len(keys)))
    for i, key in enumerate(keys):
        kind = prop_kind(key)
        if kind == "reflectivity":
            q = _loguniform(rng, *LOG_Q, size=rows)
            mode = rng.choice(3, size=rows, p=REFL_MIX)
            x[:, i] = np.where(mode == 0, ub[i] - span[i] * q, np.where(mode == 1, lb[i] + span[i] * q, x[:, i]))
        elif kind == "power":
            x[:, i] = lb[i] + span[i] * rng.random(rows) ** POWER_EXP
        elif kind in ("length", "mass"):
            x[:, i] = _loguniform(rng, max(lb[i], 1e-12), ub[i], size=rows)
    return np.clip(x, lb, ub)


def resonant_x(rng, keys, lb, ub, rows: int, margin: float = 0.02) -> np.ndarray:
    from nc_sweep import starts
    from pf_sweep import TUNING_SAT
    x = starts("power", keys, np.asarray(lb, float), np.asarray(ub, float), rows, rng, margin)
    tun = np.array([prop_kind(k) == "tuning" for k in keys])
    x[:, tun] = np.where(rng.random((rows, tun.sum())) < 0.5, 1.0, -1.0) * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    return x


# ----------------------------------------------------------------------------
# Topology roles for the structure prior
# ----------------------------------------------------------------------------
def parse_topology(topology: str):
    interior, boundary = topology.split("-")
    return dict(zip(_INTERIOR, interior)), dict(zip(_BOUNDARY, boundary))


def length_spaces(key: str) -> list:
    """Space names of a length key: "'m01_mt11'|'length'" -> ['m01_mt11']. Grouped keys (pair_key shows only
    the first two members of a 3-member grid group) are expanded over the grid index that differs."""
    a, b = key.split("|", 1)
    out = []
    for part in (a, b):
        v = ast.literal_eval(part)
        if isinstance(v, list):
            out.append(v[0])
        elif v != "length":
            out.append(v)
    if len(out) == 2 and out[0] != out[1]:
        diff = [i for i, (c1, c2) in enumerate(zip(out[0], out[1])) if c1 != c2]
        if len(out[0]) == len(out[1]) and diff and all(out[0][i].isdigit() for i in diff):
            full = []
            for g in "123":
                name = list(out[0])
                for i in diff:
                    name[i] = g
                full.append("".join(name))
            return full
    return out


def sides(keys, topology: str) -> dict:
    """{cell: [(near_mirror, far_mirror, length_index, far_boundary_type or None), ...]}."""
    cells, ports = parse_topology(topology)
    by_mirror = {}
    for i, key in enumerate(keys):
        if prop_kind(key) != "length":
            continue
        for space in length_spaces(key):
            m1, m2 = space.split("_")
            by_mirror[m1], by_mirror[m2] = (m2, i), (m1, i)
    out = {}
    for cell in cells:
        rows = []
        for s in "lrtb":
            near = f"m{s}{cell}"
            if near not in by_mirror:
                continue
            far, i = by_mirror[near]
            far_type = ports.get(far[1:]) if len(far) == 3 else None  # boundary mirror 'mXY'
            if far_type in ("D", "H"):
                continue
            rows.append((near, far, i, far_type))
        out[cell] = rows
    return out


def structure_x(rng, keys, lb, ub, rows: int, topology: str):
    """physics_x plus the mechanism rules; returns (x, roles) where roles counts the applied rules."""
    lb, ub = np.asarray(lb, float), np.asarray(ub, float)
    x = physics_x(rng, keys, lb, ub, rows)
    index = {k: i for i, k in enumerate(keys)}
    cells, _ = parse_topology(topology)
    side_map = sides(keys, topology)
    circ = [c for c in cells if cells[c] in "EFGH" and len(side_map[c]) >= 2]
    active_pool = circ or [c for c in cells if len(side_map[c]) >= 2]
    mass_i = [i for i, k in enumerate(keys) if prop_kind(k) == "mass"]
    roles = dict(circulators=len(circ), arms=0, light=0, rows=rows)

    def put(r, key, value, taken):
        i = index.get(key)
        if i is not None and i not in taken:
            x[r, i] = np.clip(value, lb[i], ub[i])
            taken.add(i)

    def one_minus(q):
        return 1.0 - q

    for r in range(rows):
        taken = set()
        for i, key in enumerate(keys):
            if prop_kind(key) == "power":
                put(r, key, lb[i] + (ub[i] - lb[i]) * rng.uniform(*LASER_POWER), taken)
        if not active_pool:
            continue
        chosen = [active_pool[rng.integers(len(active_pool))]]
        others = [c for c in active_pool if c != chosen[0]]
        if others and rng.random() < SECOND_CELL_P:
            chosen.append(others[rng.integers(len(others))])
        for n_cell, cell in enumerate(chosen):
            opts = list(side_map[cell])
            order = rng.permutation(len(opts))
            for j, o in enumerate(order[:3 if n_cell == 0 else 2]):
                near, far, li, far_type = opts[o]
                if li in taken:
                    continue
                if j < 2:  # arm
                    put(r, keys[li], ub[li], taken)
                    put(r, f"'{near}'|'reflectivity'", one_minus(_loguniform(rng, *ARM_COUPLER)), taken)
                    end = ARM_COUPLER if far_type == "L" else ARM_END
                    put(r, f"'{far}'|'reflectivity'", one_minus(_loguniform(rng, *end)), taken)
                    roles["arms"] += 1
                else:  # light cavity
                    put(r, keys[li], _loguniform(rng, *LIGHT_LENGTH), taken)
                    put(r, f"'{near}'|'reflectivity'", one_minus(_loguniform(rng, *LIGHT_COUPLER)), taken)
                    put(r, f"'{far}'|'reflectivity'", one_minus(_loguniform(rng, *LIGHT_WALL)), taken)
                    for m in (near, far):
                        put(r, f"'{m}sus'|'mass'", _loguniform(rng, *LIGHT_MASS), taken)
                    roles["light"] += 1
        for i in mass_i:
            if i not in taken:
                x[r, i] = np.clip(_loguniform(rng, *HEAVY_MASS), lb[i], ub[i])
    return x, roles

"""Grid units of a 3x3 UIFO parameter vector (Oct 30, DM2/TS1).

A unit is an interior cell XY (mirrors ml/mr/mt/mb XY with their sus masses, centerXY) or a boundary port PQ (mPQ,
mPQsus, boundaryPQ*). A key that names two units (a space such as mr11_ml12 or m01_mt11) belongs to both blocks but
to neither unit's own keys. Type-matched mapping copies a donor unit of the same type letter (cell A-H, port L/S/D/H)
onto a target unit by substituting its coordinate in the key.
"""
import re

import numpy as np

import s2ft_base as B

TOKEN = re.compile(r"(center|boundary|ml|mr|mt|mb|m)(\d\d)")
CELL_PREFIX = ('center', 'ml', 'mr', 'mt', 'mb')


def units_of(key):
    return {(('cell' if p in CELL_PREFIX else 'port'), c) for p, c in TOKEN.findall(key)}


def blocks(keys):
    """{(kind, coord): [indices of keys touching the unit]}"""
    out = {}
    for i, k in enumerate(keys):
        for u in units_of(k):
            out.setdefault(u, []).append(i)
    return out


def own_keys(keys):
    """{(kind, coord): [indices of keys naming only that unit]}"""
    out = {}
    for i, k in enumerate(keys):
        us = units_of(k)
        if len(us) == 1:
            out.setdefault(next(iter(us)), []).append(i)
    return out


def unit_types(topology):
    interior, boundary = topology.split('-')
    t = {('cell', c): x for c, x in zip(B._INTERIOR, interior)}
    t.update({('port', c): x for c, x in zip(B._BOUNDARY, boundary)})
    return t


def substitute(key, src, dst):
    return TOKEN.sub(lambda m: m.group(1) + (dst if m.group(2) == src else m.group(2)), key)


def manhattan(a, b):
    return abs(int(a[0]) - int(b[0])) + abs(int(a[1]) - int(b[1]))


def copy_unit(x, keys, own, target_unit, donor_kv, donor_unit, lb, ub):
    """Copy the donor unit's own values onto the target unit's own keys; returns the number copied."""
    n = 0
    for i in own.get(target_unit, []):
        k2 = substitute(keys[i], target_unit[1], donor_unit[1])
        if k2 in donor_kv:
            x[i] = float(np.clip(donor_kv[k2], lb[i], ub[i]))
            n += 1
    return n


def type_matched(x_pos, keys, target_topology, donor_kv, donor_topology, lb, ub):
    """Positional transplant x_pos with every type-mismatched unit replaced by the nearest same-type donor unit."""
    tt, dt = unit_types(target_topology), unit_types(donor_topology)
    own = own_keys(keys)
    x, mapped = np.array(x_pos, dtype=np.float64), 0
    for u, t in tt.items():
        if dt.get(u) == t:
            continue
        cands = [v for v, s in dt.items() if v[0] == u[0] and s == t]
        if not cands:
            continue
        v = min(cands, key=lambda v: (manhattan(u[1], v[1]), v[1]))
        mapped += copy_unit(x, keys, own, u, donor_kv, v, lb, ub) > 0
    return x, mapped

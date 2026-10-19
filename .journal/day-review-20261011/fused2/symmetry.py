"""Exact C4 symmetry of the UIFO grid: rotate a solved design together with its topology.

A clockwise quarter turn maps grid position (x=row, y=col) on the 5×5 index grid to
(y, 4 − x), cell mirrors l→t→r→b→l, beamsplitter orientations left→top→right→bottom
(A→C→B→D, E→G→F→H) and boundary port types with their positions. Horizontal and
vertical spaces swap, which only flips the sign of the GW signal, so the rotated design
on the rotated topology has the same loss (verified in lab/tests/test_structgen.py).
Keys of the rotated entry are taken from the rotated problem's own optimization_pairs.
"""
from __future__ import annotations

import re

BOUNDARY = ['01', '02', '03', '10', '14', '20', '24', '30', '34', '41', '42', '43']
INTERIOR = [f'{x}{y}' for x in '123' for y in '123']
TURN_ORIENT = {'A': 'C', 'C': 'B', 'B': 'D', 'D': 'A', 'E': 'G', 'G': 'F', 'F': 'H', 'H': 'E'}
TURN_SIDE = {'l': 't', 't': 'r', 'r': 'b', 'b': 'l'}


def turn_pos(xy: str) -> str:
    x, y = int(xy[0]), int(xy[1])
    return f'{y}{4 - x}'


def turn_topology(topology: str) -> str:
    interior, boundary = topology.split('-')
    cells = dict(zip(INTERIOR, interior))
    ports = dict(zip(BOUNDARY, boundary))
    new_cells = {turn_pos(p): TURN_ORIENT[c] for p, c in cells.items()}
    new_ports = {turn_pos(p): t for p, t in ports.items()}
    return ''.join(new_cells[p] for p in INTERIOR) + '-' + ''.join(new_ports[p] for p in BOUNDARY)


def turn_component(name: str) -> str:
    m = re.fullmatch(r'(center|boundary)(\d\d)(.*)', name)
    if m:
        return m.group(1) + turn_pos(m.group(2)) + m.group(3)
    m = re.fullmatch(r'm([ltrb])(\d\d)(sus)?', name)
    if m:
        return 'm' + TURN_SIDE[m.group(1)] + turn_pos(m.group(2)) + (m.group(3) or '')
    m = re.fullmatch(r'm(\d\d)(sus)?', name)
    if m:
        return 'm' + turn_pos(m.group(1)) + (m.group(2) or '')
    raise ValueError(f'unknown component {name!r}')


def _space(name: str) -> frozenset:
    return frozenset(turn_component(part) for part in name.split('_'))


def _parse(key: str):
    """'comp'|'prop' -> ('comp', 'prop'); grouped length key -> (spaces tuple, 'length')."""
    left, right = key.split('|', 1)
    if left.startswith('['):
        names = re.findall(r"\['([^']+)', 'length'\]", key)
        return tuple(names), 'length'
    return left.strip("'"), right.strip("'")


def turn_values(kv: dict) -> dict:
    """Donor {key: value} -> {(turned component | frozenset space), prop): value}."""
    out = {}
    for key, value in kv.items():
        comp, prop = _parse(key)
        if isinstance(comp, tuple):  # tied group: every listed member carries the value
            for space in comp:
                out[(_space(space), prop)] = value
        elif prop == 'length':
            out[(_space(comp), prop)] = value
        else:
            out[(turn_component(comp), prop)] = value
    return out


def turn_entry(entry: dict, pairs_for) -> dict:
    """Rotate a library entry by a quarter turn; pairs_for(topology) gives that problem's
    optimization_pairs. Keys the rotated problem has but the donor lacks stay absent."""
    topology = turn_topology(entry['topology'])
    values = turn_values(entry['kv'])
    kv = {}
    for pair in pairs_for(topology):
        key = f"{repr(pair[0])}|{repr(pair[1])}"
        comp, prop = _parse(key)
        if isinstance(comp, tuple):
            hit = [values.get((frozenset(c.split('_')), prop)) for c in comp]
            hit = [v for v in hit if v is not None]
            if hit:
                kv[key] = hit[0]
        elif prop == 'length':
            v = values.get((frozenset(comp.split('_')), prop))
            if v is not None:
                kv[key] = v
        elif (comp, prop) in values:
            kv[key] = values[(comp, prop)]
    return dict(entry, topology=topology, kv=kv, rotation=entry.get('rotation', 0) + 1)


def augment(entries, pairs_for, max_loss=0.0):
    """Entries plus their three quarter turns for designs with loss <= max_loss."""
    out = list(entries)
    for e in entries:
        if e['loss'] > max_loss:
            continue
        cur = e
        for _ in range(3):
            cur = turn_entry(cur, pairs_for)
            out.append(cur)
    return out

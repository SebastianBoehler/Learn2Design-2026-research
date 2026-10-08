"""Translate GW Detector Zoo designs (Urania, Krenn/Drori/Adhikari, PRX 15, 021012)
into Learn2Design UIFO parameter values.

The zoo's PyKat files use the same quasi-universal interferometer as Differometor:
cell B{col}_{row} with mirrors MB{col}_{row}_{l,u,r,d} at one metre, boundary mirrors
ML_{a}_{b}, inter-cell spaces mRL_{col}_{row} / mUD_{col}_{row} tied per column/row,
and the Finesse port order (n1..n4) equals Differometor's (left, top, right, bottom).
Our cells are center{row}{col}; boundary m0c (top), mr0 (left), mr4 (right), m4c
(bottom). `parse` returns the zoo's own topology string and a component-level value
table; `values_for` maps it onto any problem's `optimization_pairs`.
"""
from __future__ import annotations

import re

import numpy as np

SIDE = {'l': 'ml', 'u': 'mt', 'r': 'mr', 'd': 'mb'}
# Our orientation -> beamsplitter port connected to [ml, mt, mr, mb] (differometor.setups.uifo)
PORTS = {'left': ['left', 'top', 'right', 'bottom'], 'top': ['bottom', 'left', 'top', 'right'],
         'right': ['right', 'bottom', 'left', 'top'], 'bottom': ['top', 'right', 'bottom', 'left']}
LETTER = {('bs', 'left'): 'A', ('bs', 'right'): 'B', ('bs', 'top'): 'C', ('bs', 'bottom'): 'D',
          ('dbs', 'left'): 'E', ('dbs', 'right'): 'F', ('dbs', 'top'): 'G', ('dbs', 'bottom'): 'H'}
BOUNDARY_ORDER = ['01', '02', '03', '10', '14', '20', '24', '30', '34', '41', '42', '43']


def _ours(a, b):
    """Zoo boundary/grid index (col a, row b) -> our boundary position string."""
    if a == 0:
        return f'{b}0'
    if a == 4:
        return f'{b}4'
    if b == 0:
        return f'0{a}'
    return f'4{a}'


def parse(text, detector='H', idle='L'):
    """Return (topology_string, values) where values maps (component, property) -> float."""
    const = {m[0]: float(m[1]) for m in re.findall(r'^const (\S+) (\S+)', text, re.M)}

    def num(tok):
        return const[tok[1:]] if tok.startswith('$') else float(tok)

    vals, centers, ports = {}, {}, {}
    det_pos = None
    for line in text.splitlines():
        tok = line.split()
        if not tok:
            continue
        if tok[0] in ('bs1', 'dbs') and re.fullmatch(r'B\d_\d', tok[1]):
            c, r = tok[1][1], tok[1][3]
            nodes = tok[-4:]
            mirror_of = {n[-1]: i for i, n in enumerate(nodes)}  # side letter -> port index
            names = ['left', 'top', 'right', 'bottom']
            wanted = [names[mirror_of[s]] for s in 'lurd']  # ports facing ml, mt, mr, mb
            orient = next(o for o, p in PORTS.items() if p == wanted)
            centers[f'{r}{c}'] = LETTER[('bs' if tok[0] == 'bs1' else 'dbs', orient)]
            if tok[0] == 'bs1':
                vals[(f'center{r}{c}', 'reflectivity')] = 1.0 - num(tok[2])
                vals[(f'center{r}{c}', 'tuning')] = num(tok[4])
        elif tok[0] == 'm1':
            t, phi, inner = num(tok[2]), num(tok[4]), tok[6]
            m = re.fullmatch(r'nMB(\d)_(\d)_([lurd])Setup', inner)
            if re.fullmatch(r'MB\d_\d_[lurd]', tok[1]):
                c, r, s = tok[1][2], tok[1][4], tok[1][6]
                name = f'{SIDE[s]}{r}{c}'
            elif m is None:
                continue  # filter cavities etc. outside the grid have no counterpart
            else:  # boundary mirror: inner node faces the grid cell it is attached to
                a, b = int(m.group(1)), int(m.group(2))
                name = 'm' + _ours(a, b)
                if tok[1] == 'MDet':
                    det_pos = _ours(a, b)
            vals[(name, 'reflectivity')] = 1.0 - t
            vals[(name, 'tuning')] = phi
            _mirror_names[tok[1]] = name
        elif tok[0] == 'attr' and tok[2] == 'mass' and tok[1] in _mirror_names:
            vals[(_mirror_names[tok[1]] + 'sus', 'mass')] = num(tok[3])
        elif tok[0] == 'l' and re.fullmatch(r'L_\d_\d', tok[1]):
            pos = _ours(int(tok[1][2]), int(tok[1][4]))
            ports[pos] = 'L'
            vals[(f'boundary{pos}', 'power')] = num(tok[2])
        elif tok[0] == 'sq' and re.fullmatch(r'L_\d_\d', tok[1]):
            pos = _ours(int(tok[1][2]), int(tok[1][4]))
            ports[pos] = 'S'
            vals[(f'boundary{pos}', 'db')] = num(tok[3])
            vals[(f'boundary{pos}', 'angle')] = num(tok[4])
        elif tok[0] == 's' and re.fullmatch(r'm(RL|UD)_\d_\d', tok[1]):
            a, b, length = int(tok[1][4]), int(tok[1][6]), num(tok[2])
            if tok[1][1:3] == 'RL':  # between col a and a+1 in row b
                name = (f'm{b}0_ml{b}1' if a == 0 else f'mr{b}3_m{b}4' if a == 3
                        else f'mr{b}{a}_ml{b}{a + 1}')
            else:  # between row b and b+1 in col a
                name = (f'm0{a}_mt1{a}' if b == 0 else f'mb3{a}_m4{a}' if b == 3
                        else f'mt{b + 1}{a}_mb{b}{a}')
            vals[(name, 'length')] = length
    _mirror_names.clear()
    if det_pos is not None:
        ports[det_pos] = detector
    for pos in BOUNDARY_ORDER:
        if pos not in ports:
            ports[pos] = idle
            if idle == 'L':
                vals[(f'boundary{pos}', 'power')] = 0.0
    interior = ''.join(centers[f'{r}{c}'] for r in '123' for c in '123')
    return interior + '-' + ''.join(ports[p] for p in BOUNDARY_ORDER), vals


_mirror_names: dict = {}


def values_for(pairs, vals, bounds):
    """Bounded parameter vector for `pairs` (problem.optimization_pairs); unknown entries
    take the bounds midpoint, everything is clipped to bounds. Returns (vector, n_matched)."""
    lo, hi = np.asarray(bounds[0], float), np.asarray(bounds[1], float)
    x = (lo + hi) / 2
    hit = 0
    for i, pair in enumerate(pairs):
        first = pair[0] if isinstance(pair[0], (list, tuple)) else pair
        key = (first[0], first[1])
        if key in vals:
            x[i] = vals[key]
            hit += 1
    return np.clip(x, lo, hi), hit

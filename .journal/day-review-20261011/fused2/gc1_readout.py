"""GC1 readout (predeclared Oct 31, before any GC1 run): do continuation schedules grow structure that rule-built
starts lack?

Controls on the same 20 targets and budget: INIT1 stage A (library transplants) and NC1 uniform (the relax arm's own
starts, without a schedule). Per target: each arm's best and 8th-best merit@1500 and starts below 0 among the 64
continued. Effects (arm − control), bootstrap 95 % CI over the 20 targets and wins:
  each arm − library                 does any schedule reach the library's depth?
  relax − NC1 uniform  (same starts) effect of power-limit continuation
  grayplain − NC1 uniform            effect of centred starts
  gray − grayplain     (same starts) effect of hardening
  grayrelax − gray     (same starts) power continuation on top of hardening
Stage-2 bar as for NC1: an arm whose best@1500 is about −0.75 on most targets would earn a 4 h confirmation (separate
approval). Effect sizes only.

    python gc1_readout.py > data/gc1-20261031/readout.txt
"""
import json
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot

G, N, L = Path('data/gc1-20261031/raw'), Path('data/nc1-20261031/raw'), Path('data/init1-20261030/raw')
ARMS = ('relax', 'grayplain', 'gray', 'grayrelax')


def stats(m):
    m = np.sort(np.asarray(m))
    return m[0], m[7], int((m < 0).sum())


def main():
    rows = {k: [] for k in ('library', 'nc_uniform') + ARMS}
    for c in CASES:
        g = json.load(open(G / f'{c}.json'))
        nc = json.load(open(N / f'{c}.json'))
        assert g['topology_seed'] == nc['topology_seed'], c
        lib = [r['curve']['1500'] for r in json.load(open(L / f'isw-{c}/sweep.json'))['rows'] if '1500' in r['curve']]
        rows['library'].append(stats(lib))
        rows['nc_uniform'].append(stats(nc['arms']['uniform']['deep_curve']['1500']))
        for a in ARMS:
            rows[a].append(stats(g['arms'][a]['deep_curve']['1500']))
    R = {k: np.array(v, float) for k, v in rows.items()}
    print(f'{"case":<8}' + ''.join(f'{k:>13}' for k in R))
    for i, c in enumerate(CASES):
        print(f'{c:<8}' + ''.join(f'{R[k][i, 0]:>13.3f}' for k in R))
    print('\nmean best@1500: ' + ', '.join(f'{k} {R[k][:, 0].mean():+.3f}' for k in R))
    print('mean starts below 0 (of 64): ' + ', '.join(f'{k} {R[k][:, 2].mean():.1f}' for k in R))
    pairs = [(a, 'library') for a in ARMS] + [('relax', 'nc_uniform'), ('grayplain', 'nc_uniform'),
                                               ('gray', 'grayplain'), ('grayrelax', 'gray')]
    for col, name in ((0, 'best'), (1, '8th')):
        print(f'\n== {name} merit@1500: first − second (negative = first deeper) ==')
        for a, b in pairs:
            d = R[a][:, col] - R[b][:, col]
            print(f'{a:>10} − {b:<11} {boot(d)}  first better on {(d < 0).sum()}/20')


if __name__ == '__main__':
    main()

"""NC1 readout (Oct 31): rule-built start classes against the library sweep at equal cost.

Predeclared in docs/research/2026-10-31-init1-partial-and-plans.md (Plan 2). Control is INIT1 stage A
(data/init1-20261030/raw/isw-*/sweep.json): same 1184 starts, 300 Adam steps, best 64 to 1500, same merit.
Per target: each arm's best and 8th-best merit at 1500 minus the library's, and starts below 0 at 1500;
bootstrap 95 % CI over the 20 targets and wins (arm lower than library).

    python nc1_readout.py > data/nc1-20261031/readout-20261031.txt
"""
import json
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot

N = Path('data/nc1-20261031/raw')
L = Path('data/init1-20261030/raw')
ARMS = ('uniform', 'skeleton', 'power')


def lib(c):
    s = json.load(open(L / f'isw-{c}/sweep.json'))
    return s, np.sort([r['curve']['1500'] for r in s['rows'] if '1500' in r['curve']])


def main():
    print('== NC1: merit at 1500 steps (lower is better); arm − library per target ==')
    print(f'{"case":<8}{"lib best":>9}{"lib 8th":>9}{"n<0":>5}' + ''.join(f'{a + " best":>15}{"8th":>8}{"n<0":>5}' for a in ARMS))
    d = {a: {'best': [], '8th': []} for a in ARMS}
    neg = {a: [] for a in ('library',) + ARMS}
    for c in CASES:
        s, lm = lib(c)
        r = json.load(open(N / f'{c}.json'))
        assert r['topology_seed'] == s.get('topology_seed', r['topology_seed']), c
        neg['library'].append(int((lm < 0).sum()))
        line = f'{c:<8}{lm[0]:>9.3f}{lm[7]:>9.3f}{neg["library"][-1]:>5}'
        for a in ARMS:
            m = np.sort(r['arms'][a]['deep_curve']['1500'])
            d[a]['best'].append(m[0] - lm[0]); d[a]['8th'].append(m[7] - lm[7]); neg[a].append(int((m < 0).sum()))
            line += f'{m[0]:>15.3f}{m[7]:>8.3f}{neg[a][-1]:>5}'
        print(line)
    for a in ARMS:
        for k in ('best', '8th'):
            x = np.array(d[a][k])
            print(f'{a:<9}{k:<5} arm − library: {boot(x)}  arm better on {(x < 0).sum()}/{len(x)}')
    for g, sl in (('R4', slice(0, 10)), ('R3', slice(10, 20))):
        for a in ARMS:
            print(f'  {g} {a:<9} best arm − library: {boot(np.array(d[a]["best"][sl]))}')
    print('starts below 0 at 1500 (of 64 continued), mean over targets: '
          + ', '.join(f'{k} {np.mean(v):.1f}' for k, v in neg.items()))


if __name__ == '__main__':
    main()

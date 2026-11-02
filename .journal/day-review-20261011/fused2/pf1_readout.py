"""PF1 readout (pre-registered Nov 2, docs/research/2026-11-02-pf1-protocol.md): physics-built starts against the library
sweep and NC1 power at equal cost.

Controls on the same 20 targets: INIT1 stage A (library, data/init1-20261030/raw/isw-*/sweep.json) and NC1 power
(data/nc1-20261031/raw), whose starts PF1 reuses start by start. Merit at 300 and 1500 steps, lower is better.
Per target: best and 8th-best merit; arm − library, arm − NC1 power and the ingredient steps pfres − resonly and
pfroute − pfres; starts below 0 at 1500 (of 64 continued). Bootstrap 95 % CI over targets, R4/R3 split.
Finals census: hot legs and resonant tunings of each arm's best 16 (pf0_power_census tracer, CPU).

    python pf1_readout.py data/pf1-2026110x/raw > data/pf1-2026110x/readout.txt
"""
import json, sys
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot
from nc1_readout import lib

ARMS = ('resonly', 'pfres', 'pfroute')
NC1 = Path('data/nc1-20261031/raw')
STEPS = ('300', '1500')


def stats(m):
    m = np.sort(np.asarray(m))
    return m[0], m[7]


def merits(r, step):
    return r['deep_curve'][step] if step == '1500' else r['curve'][step]


def main(raw):
    raw = Path(raw)
    present = [c for c in CASES if (raw / f'{c}.json').exists()]
    print(f'targets with a PF1 result: {len(present)}/{len(CASES)}; missing: {sorted(set(CASES) - set(present)) or "none"}')
    rows = {}
    for c in present:
        r = json.load(open(raw / f'{c}.json'))
        n = json.load(open(NC1 / f'{c}.json'))
        s, lm = lib(c)
        assert r['topology_seed'] == n['topology_seed'], c
        lib300 = np.sort([x['curve']['300'] for x in s['rows'] if '300' in x['curve']])
        rows[c] = dict(library={'300': (lib300[0], lib300[7]), '1500': (lm[0], lm[7])},
                       ncpower={k: stats(merits(n['arms']['power'], k)) for k in STEPS},
                       neg={'library': int((lm < 0).sum()), 'ncpower': int((np.array(n['arms']['power']['deep_curve']['1500']) < 0).sum())})
        for a in ARMS:
            if a in r['arms']:
                rows[c][a] = {k: stats(merits(r['arms'][a], k)) for k in STEPS}
                rows[c]['neg'][a] = int((np.array(r['arms'][a]['deep_curve']['1500']) < 0).sum())
    print(f'\n{"case":<8}' + ''.join(f'{a:>18}' for a in ('library', 'ncpower') + ARMS) + '   (best / 8th at 1500)')
    for c, v in rows.items():
        print(f'{c:<8}' + ''.join(f'{v[a]["1500"][0]:>10.3f}{v[a]["1500"][1]:>8.3f}' if a in v else f'{"-":>18}'
                                  for a in ('library', 'ncpower') + ARMS))
    pairs = [(a, 'library') for a in ARMS] + [(a, 'ncpower') for a in ARMS] + [('pfres', 'resonly'), ('pfroute', 'pfres')]
    for step in STEPS:
        print(f'\n== differences at {step} steps (negative: first arm deeper) ==')
        for x, y in pairs:
            for j, k in enumerate(('best', '8th')):
                d = np.array([v[x][step][j] - v[y][step][j] for v in rows.values() if x in v and y in v])
                if len(d):
                    print(f'{x:>8} − {y:<8}{k:<5} {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
        for x, y in [(a, 'library') for a in ARMS]:
            for g in ('r4', 'r3'):
                d = np.array([v[x][step][0] - v[y][step][0] for c, v in rows.items() if c.startswith(g) and x in v])
                if len(d):
                    print(f'  {g.upper()} {x:>8} − {y:<8}best {boot(d)}')
    print('\n== share of NC1 power\'s gap to the library closed, 1 − (arm − lib) / (ncpower − lib), on target means ==')
    rng = np.random.default_rng(0)
    for a in ARMS:
        for j, k in enumerate(('best', '8th')):
            v = [w for w in rows.values() if a in w]
            if not v:
                continue
            arm = np.array([w[a]['1500'][j] - w['library']['1500'][j] for w in v])
            nc = np.array([w['ncpower']['1500'][j] - w['library']['1500'][j] for w in v])
            idx = rng.integers(len(v), size=(20000, len(v)))
            bs = 1.0 - arm[idx].mean(1) / nc[idx].mean(1)
            print(f'{a:>8} {k:<5} {1.0 - arm.mean() / nc.mean():+.3f}  CI {np.quantile(bs, 0.025):+.3f} .. '
                  f'{np.quantile(bs, 0.975):+.3f}')
    print('\nstarts below 0 at 1500 (of 64 continued), mean over targets: '
          + ', '.join(f'{a} {np.mean([v["neg"][a] for v in rows.values() if a in v["neg"]]):.1f}'
                      for a in ('library', 'ncpower') + ARMS))
    census(raw, present)


def census(raw, present):
    """Hot legs (both ends above 3 MW), series pairs and resonant tunings of each arm's best 16 finals."""
    from dfbench.problems import UIFOProblem
    from pf0_power_census import tracer
    print('\n== finals census (best 16 per arm and target) ==')
    acc = {a: dict(n3=[], ser=[], res=[]) for a in ARMS}
    for c in present:
        r = json.load(open(raw / f'{c}.json'))
        tr = tracer(UIFOProblem(size=3, n_frequencies=50, topology_seed=r['topology_seed']))
        for a in ARMS:
            if a not in r['arms']:
                continue
            v = r['arms'][a]
            ti = [i for i, k in enumerate(v['keys']) if "'tuning'" in k]
            for x in v['best16_x']:
                t = tr(x)
                acc[a]['n3'].append(t['n3']); acc[a]['ser'].append(t['series3'] > 0)
                acc[a]['res'].extend(np.abs(((np.asarray(x)[ti] + 90.0) % 180.0) - 90.0) < 0.01)
    for a, v in acc.items():
        if v['n3']:
            print(f'  {a:<8} designs {len(v["n3"]):4d}  legs>3MW mean {np.mean(v["n3"]):.2f}  '
                  f'series pair {np.mean(v["ser"]):.2f}  tunings within 0.01 deg of k*180 {np.mean(v["res"]):.2f}')
    print('  PF0 reference: library 4 h 2.65 / 0.80 / 0.81; generic finals 0.14 / 0.00 / 0.03-0.04')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/pf1/raw')

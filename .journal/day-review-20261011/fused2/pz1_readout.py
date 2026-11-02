"""PZ1 readout (pre-registered Nov 2, docs/research/2026-11-02-pz1-protocol.md): lock as start value, as
parametrisation, and as the library's share.

Arms (pz_sweep.py) and their paired measured arms on the same 20 targets and budget:
  chart   vs NC1 power (data/nc1-20261031/raw, same starts)       parametrisation alone
  resmid  vs PF1 resonly (data/pf1-20261102/raw, same physics)    lock without the bound's protection
  librand vs library (INIT1 stage A sweep, same transplants)      the library without its lock
Per target best and 8th-best merit at 300 and 1500 steps; differences with bootstrap 95 % CI over targets; shares of
the NC1 power − library gap; starts below 0; finals census (pf0_power_census tracer, CPU).

    python pz1_readout.py data/pz1-2026110x/raw > data/pz1-2026110x/readout.txt
"""
import json, sys
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot
from nc1_readout import lib
from pf1_readout import STEPS, merits, stats

ARMS = ('chart', 'resmid', 'librand')
NC1, PF1 = Path('data/nc1-20261031/raw'), Path('data/pf1-20261102/raw')
REF = ('library', 'ncpower', 'resonly')
PAIRS = [('chart', 'ncpower'), ('resmid', 'resonly'), ('librand', 'library'), ('chart', 'resonly'),
         ('chart', 'library'), ('resmid', 'library'), ('librand', 'ncpower')]


def load(raw):
    rows = {}
    for c in CASES:
        if not (raw / f'{c}.json').exists():
            continue
        r = json.load(open(raw / f'{c}.json'))
        n, p = json.load(open(NC1 / f'{c}.json')), json.load(open(PF1 / f'{c}.json'))
        s, lm = lib(c)
        assert r['topology_seed'] == n['topology_seed'] == p['topology_seed'], c
        lib300 = np.sort([x['curve']['300'] for x in s['rows'] if '300' in x['curve']])
        v = dict(library={'300': (lib300[0], lib300[7]), '1500': (lm[0], lm[7])},
                 ncpower={k: stats(merits(n['arms']['power'], k)) for k in STEPS},
                 resonly={k: stats(merits(p['arms']['resonly'], k)) for k in STEPS},
                 neg={'library': int((lm < 0).sum()),
                      'ncpower': int((np.array(n['arms']['power']['deep_curve']['1500']) < 0).sum()),
                      'resonly': int((np.array(p['arms']['resonly']['deep_curve']['1500']) < 0).sum())})
        for a in ARMS:
            if a in r['arms']:
                v[a] = {k: stats(merits(r['arms'][a], k)) for k in STEPS}
                v['neg'][a] = int((np.array(r['arms'][a]['deep_curve']['1500']) < 0).sum())
        rows[c] = v
    return rows


def share(rows, a, j, rng):
    """1 − (a − library) / (ncpower − library) on target means: the share of NC1 power's gap that arm a closes."""
    v = [w for w in rows.values() if a in w]
    arm = np.array([w[a]['1500'][j] - w['library']['1500'][j] for w in v])
    nc = np.array([w['ncpower']['1500'][j] - w['library']['1500'][j] for w in v])
    idx = rng.integers(len(v), size=(20000, len(v)))
    bs = 1.0 - arm[idx].mean(1) / nc[idx].mean(1)
    return f'{1.0 - arm.mean() / nc.mean():+.3f}  CI {np.quantile(bs, 0.025):+.3f} .. {np.quantile(bs, 0.975):+.3f}'


def main(raw):
    raw = Path(raw)
    rows = load(raw)
    print(f'targets with a PZ1 result: {len(rows)}/{len(CASES)}; missing: {sorted(set(CASES) - set(rows)) or "none"}')
    cols = REF + ARMS
    print(f'\n{"case":<8}' + ''.join(f'{a:>18}' for a in cols) + '   (best / 8th at 1500)')
    for c, v in rows.items():
        print(f'{c:<8}' + ''.join(f'{v[a]["1500"][0]:>10.3f}{v[a]["1500"][1]:>8.3f}' if a in v else f'{"-":>18}'
                                  for a in cols))
    for step in STEPS:
        print(f'\n== differences at {step} steps (negative: first arm deeper) ==')
        for x, y in PAIRS:
            for j, k in enumerate(('best', '8th')):
                d = np.array([v[x][step][j] - v[y][step][j] for v in rows.values() if x in v])
                if len(d):
                    print(f'{x:>8} − {y:<8}{k:<5} {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
    rng = np.random.default_rng(0)
    print("\n== share of NC1 power's gap to the library closed at 1500, 1 − (arm − lib) / (ncpower − lib) ==")
    for a in ('resonly',) + ARMS:
        for j, k in enumerate(('best', '8th')):
            if any(a in w for w in rows.values()):
                print(f'{a:>8} {k:<5} {share(rows, a, j, rng)}')
    print('  librand: 1 − share is the part of the library advantage its lock carries')
    print('\nstarts below 0 at 1500 (of 64 continued), mean over targets: '
          + ', '.join(f'{a} {np.mean([v["neg"][a] for v in rows.values() if a in v["neg"]]):.1f}'
                      for a in cols if any(a in v['neg'] for v in rows.values())))
    census(raw, list(rows))


def census(raw, present):
    from dfbench.problems import UIFOProblem
    from pf0_power_census import tracer
    print('\n== finals census (best 16 per arm and target) ==')
    acc = {a: dict(n3=[], ser=[], res=[]) for a in ARMS}
    for c in present:
        r = json.load(open(raw / f'{c}.json'))
        tr = tracer(UIFOProblem(size=3, n_frequencies=50, topology_seed=r['topology_seed']))
        for a, v in r['arms'].items():
            ti = [i for i, k in enumerate(v['keys']) if "'tuning'" in k]
            for x in v['best16_x']:
                t = tr(x)
                acc[a]['n3'].append(t['n3']); acc[a]['ser'].append(t['series3'] > 0)
                acc[a]['res'].extend(np.abs(((np.asarray(x)[ti] + 90.0) % 180.0) - 90.0) < 0.01)
    for a, v in acc.items():
        if v['n3']:
            print(f'  {a:<8} designs {len(v["n3"]):4d}  legs>3MW mean {np.mean(v["n3"]):.2f}  '
                  f'series pair {np.mean(v["ser"]):.2f}  tunings within 0.01 deg of k*180 {np.mean(v["res"]):.2f}')
    print('  references: PF1 resonly 2.23 / 0.90 / 0.79; library 4 h 2.65 / 0.80 / 0.81; generic 0.14 / 0.00 / 0.03-0.04')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/pz1/raw')

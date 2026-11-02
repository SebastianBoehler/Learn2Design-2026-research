"""PF0 readout: hot legs and resonant tunings of generic finals against library endpoints (census.jsonl from
pf0_power_census.py; tunings from the stored parameter vectors).

    python pf0_readout.py > data/pf0-20261101/readout.txt
"""
import glob, json
from collections import defaultdict

import numpy as np

rows = [json.loads(l) for l in open('data/pf0-20261101/census.jsonl') if l.startswith('{')]
by = defaultdict(list)
for r in rows:
    by[r['arm']].append(r)
    if r['arm'] != 'library-4h':
        by['generic'].append(r)
print('carrier routing (per design; hot = both end mirrors above the power)')
for arm in ['library-4h', 'generic'] + sorted(a for a in by if a.startswith(('nc1', 'gc1'))):
    v = by[arm]
    n3, n1, ser = (np.array([r[k] for r in v]) for k in ('n3', 'n1', 'series3'))
    print(f'  {arm:<15} n {len(v):4d}  legs>3MW mean {n3.mean():.2f}  >=2 legs>3MW {np.mean(n3 >= 2):.2f}  '
          f'series pair {np.mean(ser > 0):.2f}  legs>1MW mean {n1.mean():.2f}  merit median {np.median([r["merit"] for r in v]):+.3f}')

keymap = {json.load(open(f))['topology_seed']: json.load(open(f))['arms']['uniform']['keys']
          for f in glob.glob('data/nc1-20261031/raw/*.json')}


def resonant(keys, X):
    ti = [i for i, k in enumerate(keys) if "'tuning'" in k]
    return np.abs(((np.asarray(X)[:, ti] + 90.0) % 180.0) - 90.0).ravel()


print('tunings within 0.01 / 1 deg of a multiple of 180 deg')
lib = []
for f in sorted(glob.glob('data/init1-20261030/raw/*/result.json')):
    d = json.load(open(f))
    if d.get('status') == 'success' and d['topology_seed'] in keymap:
        lib.append(resonant(keymap[d['topology_seed']], [d['best_bounded']]))
r = np.concatenate(lib)
print(f'  library-4h      designs {len(lib):3d}  {np.mean(r < 0.01):.2f} / {np.mean(r < 1):.2f}')
for src in ('nc1-20261031', 'gc1-20261031'):
    per = defaultdict(list)
    for f in sorted(glob.glob(f'data/{src}/raw/*.json')):
        for arm, v in json.load(open(f))['arms'].items():
            per[arm].append(resonant(v['keys'], v['best16_x']))
    for arm, v in per.items():
        r = np.concatenate(v)
        print(f'  {src[:3]}-{arm:<11} designs {16 * len(v):3d}  {np.mean(r < 0.01):.2f} / {np.mean(r < 1):.2f}')
print('uniform tunings would give 0.0001 / 0.011')

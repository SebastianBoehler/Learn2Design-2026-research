"""HV1 readout (docs/research/2026-11-26-hv1-protocol.md): halving multistart vs H2H ctl and seament at 15/30/60 min.

    python hv1_readout.py data/hv1-20261126/raw > data/hv1-20261126/readout.txt
"""
import csv, json, sys
from pathlib import Path

import numpy as np

from h2h_readout import at
from init1_readout import boot

ARMS = ('resonly', 'lib')
CASES = [f'r4-c{c}' for c in range(1, 11)]
MARKS = (15, 30, 60)
H2H = Path('data/h2h-20261105/raw')
CKPT = Path('data/official-round4/checkpoints.csv')


def main(raw):
    raw = Path(raw)
    sea = {(int(r['run_number']), int(r['elapsed_minutes'])): float(r['best_feasible_loss'])
           for r in csv.DictReader(open(CKPT)) if r['participant_id'] == 'seament' and r['best_feasible_loss']}
    rows = {}
    for i, c in enumerate(CASES, 1):
        v = {f'seament_{m}': sea.get((i, m)) for m in MARKS}
        f = H2H / f'ctl-{c}' / 'result.json'
        if f.exists():
            d = json.load(open(f))
            v.update({f'ctl_{m}': at(d.get('curve', []), m) for m in MARKS})
        for a in ARMS:
            f = raw / f'{a}-{c}.json'
            if f.exists():
                d = json.load(open(f))
                v.update({f'{a}_{m}': at([(t, b) for t, b, _ in d['trace']], m) for m in MARKS})
                v[f'{a}_evals'] = d['evals']
        rows[c] = v
    keys = ('seament', 'ctl') + ARMS
    for m in MARKS:
        print(f'\n== best merit by {m} min ==')
        print(f'{"case":<8}' + ''.join(f'{k:>10}' for k in keys))
        for c, v in rows.items():
            print(f'{c:<8}' + ''.join(f'{v[f"{k}_{m}"]:>10.3f}' if v.get(f'{k}_{m}') is not None else f'{"-":>10}'
                                      for k in keys))
        for k in keys:
            x = [v[f'{k}_{m}'] for v in rows.values() if v.get(f'{k}_{m}') is not None]
            if x:
                print(f'  mean {k:<8} n {len(x):2d}  {np.mean(x):+.3f}')
        for x, y in [(a, 'ctl') for a in ARMS] + [(a, 'seament') for a in ARMS] + [('lib', 'resonly')]:
            d = np.array([v[f'{x}_{m}'] - v[f'{y}_{m}'] for v in rows.values()
                          if v.get(f'{x}_{m}') is not None and v.get(f'{y}_{m}') is not None])
            if len(d) > 1:
                print(f'  {x:>7} − {y:<8} n {len(d):2d}  {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
    for a in ARMS:
        e = [v[f'{a}_evals'] for v in rows.values() if f'{a}_evals' in v]
        if e:
            print(f'{a}: design evaluations per run, median {int(np.median(e))}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/hv1-20261126/raw')

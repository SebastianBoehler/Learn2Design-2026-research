"""H2H readout (pre-registered Nov 2, docs/research/2026-11-02-h2h-protocol.md): four-hour runs on the official
Round 4 topologies and optimizer seeds against seament (rank 1) and our own submission.

Arms (leonardo/h2h_cases.txt): ctl (S2fTX, lib-v4), res (resonant natives, empty library), mix (lib-v4 plus 8
resonant chains). References from the official release (data/official-round4/runs.csv): seament and s_boehler, run
number = case number. Per case: final best loss; paired differences with bootstrap 95 % CI over the cases; mean of
the 60/120-minute checkpoints from each run's curve; deepest single run.

    python h2h_readout.py data/h2h-2026110x/raw > data/h2h-2026110x/readout.txt
"""
import csv, json, sys
from pathlib import Path

import numpy as np

from init1_readout import boot

ARMS = ('ctl', 'res', 'mix')
REF = ('seament', 's_boehler')
OFFICIAL = Path('data/official-round4/runs.csv')
CASES = [f'r4-c{c}' for c in range(1, 11)]


def at(curve, minutes):
    """Best loss reached by `minutes` from a result curve of [seconds, best] (None if not reached)."""
    pts = [b for s, b in curve if s <= 60 * minutes and b is not None]
    return min(pts) if pts else None


def main(raw):
    raw = Path(raw)
    off = {(r['participant_id'], int(r['run_number'])): float(r['score_loss']) for r in csv.DictReader(open(OFFICIAL))}
    rows = {}
    for i, c in enumerate(CASES, 1):
        v = {p: off[(p, i)] for p in REF}
        for a in ARMS:
            f = raw / f'{a}-{c}' / 'result.json'
            if f.exists():
                d = json.load(open(f))
                if d.get('status') == 'success':
                    v[a] = d['best']
                    v[f'{a}_60'], v[f'{a}_120'] = at(d.get('curve', []), 60), at(d.get('curve', []), 120)
        rows[c] = v
    print(f'{"case":<8}' + ''.join(f'{k:>11}' for k in REF + ARMS))
    for c, v in rows.items():
        print(f'{c:<8}' + ''.join(f'{v[k]:>11.3f}' if k in v else f'{"-":>11}' for k in REF + ARMS))
    print('\n== paired differences of final loss (negative: first deeper) ==')
    for x, y in [(a, 'seament') for a in ARMS] + [('res', 'ctl'), ('mix', 'ctl'), ('ctl', 's_boehler')]:
        d = np.array([v[x] - v[y] for v in rows.values() if x in v and y in v])
        if len(d):
            print(f'{x:>5} − {y:<10} n {len(d):2d}  {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
    print('\n== means and deepest run ==')
    for k in REF + ARMS:
        x = np.array([v[k] for v in rows.values() if k in v])
        if len(x):
            print(f'{k:<10} n {len(x):2d}  mean {x.mean():+.3f}  deepest {x.min():+.3f}  below −0.9 {(x < -0.9).sum()}')
    for a in ARMS:
        for m in (60, 120):
            x = [v[f'{a}_{m}'] for v in rows.values() if v.get(f'{a}_{m}') is not None]
            if x:
                print(f'{a:<5} best by {m:3d} min, mean over {len(x)} runs: {np.mean(x):+.3f}')
    print('seament checkpoint means (official release): −0.78 at 60 min, −0.92 at 120 min')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/h2h/raw')

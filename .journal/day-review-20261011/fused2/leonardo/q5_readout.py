"""Q5 readout (predeclared Nov 1, before any Q5 run): do four-hour S2fTX results on Leonardo match Galvani's?

Pairs: the 16 runs in q5_cases.txt, each against the Galvani INIT1 run with the same code, topology, optimizer seed and
library (data/init1-20261030/raw/<name>/result.json). Reported, effect sizes only:
  Leonardo − Galvani best merit per pair: mean, bootstrap 95 % CI over the 16 pairs, median, Leonardo deeper on k/16
  scale: run-to-run spread on one cluster, from Galvani seed pairs (01 − 02) on the same targets and library
         (orc-r3, 6 targets; e4 lib-v4 controls, 10 targets): sd of the difference / sqrt 2 = sd of one run
  Leonardo / Galvani evaluations per second and total evaluations per pair (mean and range)
Reading: a mean difference small against the one-run spread means Galvani controls can be reused for Leonardo
arms on these targets; the CI says how small a cluster offset we can rule out.

    python leonardo/q5_readout.py > data/leonardo-q5-20261101/readout.txt
"""
import json
from pathlib import Path

import numpy as np

from init1_readout import boot

G, L = Path('data/init1-20261030'), Path('data/leonardo-q5-20261101/raw')
CASES = [ln.split()[0] for ln in open('leonardo/q5_cases.txt') if ln.strip()]


def load(p):
    d = json.load(open(p))
    assert d['status'] == 'success', p
    return d


def main():
    rows = []
    for c in CASES:
        if not (L / c / 'result.json').exists():  # Nov 1: R3 c6 hung in warmup on Leonardo and wrote no result
            print(f'{c:<22} no Leonardo result (excluded)')
            continue
        g, lo = load(G / 'raw' / c / 'result.json'), load(L / c / 'result.json')
        assert (g['topology_seed'], g['optimizer_seed'], g['library']['sha256'], g['package_sha256']) == \
            (lo['topology_seed'], lo['optimizer_seed'], lo['library']['sha256'], lo['package_sha256']), c
        rows.append((c, g['best'], lo['best'], lo['evals_per_second'] / g['evals_per_second'],
                     lo['evaluations_total'] / g['evaluations_total']))
        print(f'{c:<22} Galvani {g["best"]:+.4f}  Leonardo {lo["best"]:+.4f}  diff {lo["best"] - g["best"]:+.4f}  '
              f'evals/s ratio {rows[-1][3]:.3f}')
    d = np.array([r[2] - r[1] for r in rows])
    print(f'\nLeonardo − Galvani best: {boot(d)}  Leonardo deeper on {(d < 0).sum()}/{len(d)}')
    for i, name in ((3, 'evals/s'), (4, 'total evals')):
        x = np.array([r[i] for r in rows])
        print(f'{name} ratio L/G: mean {x.mean():.3f}  range {x.min():.3f} .. {x.max():.3f}')
    for label, fmt in (('orc-r3 (same oracle library)', 'raw/orc-r3-c{}-{}'), ('e4 lib-v4 controls', 'e4-controls/e4-c{}-{}')):
        pairs = []
        for c in range(1, 11):
            p = [G / fmt.format(c, s) / 'result.json' for s in (2026101701, 2026101702)]
            if all(q.exists() for q in p):
                pairs.append(load(p[0])['best'] - load(p[1])['best'])
        s = np.std(pairs, ddof=1) / np.sqrt(2)
        print(f'one-run spread on Galvani, {label}: sd {s:.4f} from {len(pairs)} seed pairs')


if __name__ == '__main__':
    main()

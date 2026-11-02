"""KL1 readout (pre-registered Nov 2, docs/research/2026-11-02-kl1-protocol.md): the knowledge-library ladder.

Rungs on the same 20 targets and budget: NC1 power (0), PF1 resonly (lock), KL1 marg (+ property marginals),
role (+ role values), roletun (+ the library's own tunings), library transplants (1). Per target best and 8th-best
merit at 300 and 1500 steps; each rung minus the one below and minus the library, with bootstrap 95 % CI over targets;
the share of NC1 power's gap to the library each rung closes; starts below 0; finals census.

    python kl1_readout.py data/kl1-2026110x/raw > data/kl1-2026110x/readout.txt
"""
import json, sys
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot
from nc1_readout import lib
from pf1_readout import STEPS, merits, stats
from pz1_readout import share

ARMS = ('marg', 'role', 'roletun')
NC1, PF1 = Path('data/nc1-20261031/raw'), Path('data/pf1-20261102/raw')
LADDER = ('ncpower', 'resonly', 'marg', 'role', 'roletun', 'library')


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
        v = dict(library={'300': (lib300[0], lib300[7]), '1500': (lm[0], lm[7])}, neg={'library': int((lm < 0).sum())})
        for name, arm in (('ncpower', n['arms']['power']), ('resonly', p['arms']['resonly'])) + \
                tuple((a, r['arms'][a]) for a in ARMS if a in r['arms']):
            v[name] = {k: stats(merits(arm, k)) for k in STEPS}
            v['neg'][name] = int((np.array(arm['deep_curve']['1500']) < 0).sum())
        rows[c] = v
    return rows


def main(raw):
    raw = Path(raw)
    rows = load(raw)
    print(f'targets with a KL1 result: {len(rows)}/{len(CASES)}; missing: {sorted(set(CASES) - set(rows)) or "none"}')
    print(f'\n{"case":<8}' + ''.join(f'{a:>18}' for a in LADDER) + '   (best / 8th at 1500)')
    for c, v in rows.items():
        print(f'{c:<8}' + ''.join(f'{v[a]["1500"][0]:>10.3f}{v[a]["1500"][1]:>8.3f}' if a in v else f'{"-":>18}'
                                  for a in LADDER))
    pairs = [(LADDER[i + 1], LADDER[i]) for i in range(1, len(LADDER) - 1)] + [(a, 'library') for a in ARMS]
    for step in STEPS:
        print(f'\n== differences at {step} steps (negative: first deeper) ==')
        for x, y in pairs:
            for j, k in enumerate(('best', '8th')):
                d = np.array([v[x][step][j] - v[y][step][j] for v in rows.values() if x in v and y in v])
                if len(d):
                    print(f'{x:>8} − {y:<8}{k:<5} {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
    rng = np.random.default_rng(0)
    print("\n== share of NC1 power's gap to the library closed at 1500 (ladder) ==")
    for a in ('resonly',) + ARMS:
        for j, k in enumerate(('best', '8th')):
            if any(a in w for w in rows.values()):
                print(f'{a:>8} {k:<5} {share(rows, a, j, rng)}')
    print('\nstarts below 0 at 1500 (of 64 continued), mean over targets: '
          + ', '.join(f'{a} {np.mean([v["neg"][a] for v in rows.values() if a in v["neg"]]):.1f}'
                      for a in LADDER if any(a in v['neg'] for v in rows.values())))
    census(raw, list(rows))


def census(raw, present):
    from pz1_readout import census as c
    import pz1_readout
    pz1_readout.ARMS = ARMS  # same tracer and print, over KL1's arms
    c(raw, present)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/kl1/raw')

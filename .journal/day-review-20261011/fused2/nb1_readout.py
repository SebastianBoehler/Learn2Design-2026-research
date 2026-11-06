"""NB1 readout (pre-registered Nov 6, docs/research/2026-11-06-nb1-protocol.md): neighbourhood draws in UIFO.

Rungs on the same 20 targets and budget: NC1 power (0), PF1 resonly (lock), KL1 role (lock + per-role values, m = all),
NB1 local128 / local32 / local8, GEN1 align (m = 1, when its raw is given), library transplants (1). Per target best
and 8th-best merit at 300 and 1500 steps; pre-registered pairs with bootstrap 95 % CI over targets; share of NC1
power's gap to the library; starts below 0; finals census over NB1's arms.

    python nb1_readout.py data/nb1-2026110x/raw [data/gen1-2026110x/raw] > data/nb1-2026110x/readout.txt
"""
import json, sys
from pathlib import Path

import numpy as np

from init1_readout import CASES, boot
from nc1_readout import lib
from pf1_readout import STEPS, merits, stats
from pz1_readout import share

ARMS = ('local8', 'local32', 'local128')
NC1, PF1, KL1 = Path('data/nc1-20261031/raw'), Path('data/pf1-20261102/raw'), Path('data/kl1-20261105/raw')
LADDER = ('ncpower', 'resonly', 'role', 'local128', 'local32', 'local8', 'align', 'library')
GEN1 = None
PAIRS = [('local8', 'role'), ('local32', 'role'), ('local128', 'role'), ('local8', 'local32'),
         ('library', 'local8'), ('local8', 'align'), ('library', 'align')]


def load(raw):
    rows = {}
    for c in CASES:
        if not (raw / f'{c}.json').exists():
            continue
        r = json.load(open(raw / f'{c}.json'))
        n, p, k = (json.load(open(d / f'{c}.json')) for d in (NC1, PF1, KL1))
        s, lm = lib(c)
        assert r['topology_seed'] == n['topology_seed'] == p['topology_seed'] == k['topology_seed'], c
        lib300 = np.sort([x['curve']['300'] for x in s['rows'] if '300' in x['curve']])
        v = dict(library={'300': (lib300[0], lib300[7]), '1500': (lm[0], lm[7])}, neg={'library': int((lm < 0).sum())})
        src = (('ncpower', n['arms']['power']), ('resonly', p['arms']['resonly']), ('role', k['arms']['role'])) + \
            tuple((a, r['arms'][a]) for a in ARMS if a in r['arms'])
        if GEN1 is not None and (GEN1 / f'{c}.json').exists():
            src += (('align', json.load(open(GEN1 / f'{c}.json'))['arms']['align']),)
        for name, arm in src:
            v[name] = {s_: stats(merits(arm, s_)) for s_ in STEPS}
            v['neg'][name] = int((np.array(arm['deep_curve']['1500']) < 0).sum())
        v['coverage'] = r.get('role_coverage', {}).get('mean')
        rows[c] = v
    return rows


def main(raw, gen1=None):
    global GEN1
    raw, GEN1 = Path(raw), (Path(gen1) if gen1 else None)
    rows = load(raw)
    print(f'targets with an NB1 result: {len(rows)}/{len(CASES)}; missing: {sorted(set(CASES) - set(rows)) or "none"}')
    print('role coverage of projected donors, mean over targets: '
          f'{np.mean([v["coverage"] for v in rows.values() if v["coverage"] is not None]):.2f}')
    print(f'\n{"case":<8}' + ''.join(f'{a:>18}' for a in LADDER) + '   (best / 8th at 1500)')
    for c, v in rows.items():
        print(f'{c:<8}' + ''.join(f'{v[a]["1500"][0]:>10.3f}{v[a]["1500"][1]:>8.3f}' if a in v else f'{"-":>18}'
                                  for a in LADDER))
    for step in STEPS:
        print(f'\n== differences at {step} steps (negative: first deeper) ==')
        for x, y in PAIRS:
            for j, k in enumerate(('best', '8th')):
                d = np.array([v[x][step][j] - v[y][step][j] for v in rows.values() if x in v and y in v])
                if len(d):
                    print(f'{x:>9} − {y:<9}{k:<5} {boot(d)}  first deeper on {(d < 0).sum()}/{len(d)}')
    rng = np.random.default_rng(0)
    print("\n== share of NC1 power's gap to the library closed at 1500 ==")
    for a in ('resonly', 'role') + ARMS + ('align',):
        for j, k in enumerate(('best', '8th')):
            if any(a in w for w in rows.values()):
                print(f'{a:>9} {k:<5} {share(rows, a, j, rng)}')
    print('\nstarts below 0 at 1500 (of 64 continued), mean over targets: '
          + ', '.join(f'{a} {np.mean([v["neg"][a] for v in rows.values() if a in v["neg"]]):.1f}'
                      for a in LADDER if any(a in v['neg'] for v in rows.values())))
    import pz1_readout
    pz1_readout.ARMS = ARMS  # same tracer and print, over NB1's arms
    pz1_readout.census(raw, list(rows))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/nb1/raw', sys.argv[2] if len(sys.argv) > 2 else None)

"""DM2 + TS1 readout (Oct 31) as predeclared in fable-log Oct 30 18:30.

DM2: final merit per arm; paired random − control and transplant − control with bootstrap 95 % CI over designs and
wins; per-round acceptance and the units that moved. DM1's final moves arm on the same design is shown for reference.
TS1: per target best and 8th-best merit@1500 per arm; paired donor-wise typed − positional at 300 steps (per-target
median over donors, then mean over targets), all with bootstrap 95 % CI over targets.

    python dm2_ts1_readout.py > data/dm2-ts1-readout-20261031.txt
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

D = Path('data')
CASES = [f'r4-c{c}' for c in range(1, 11)] + [f'r3-c{c}' for c in range(1, 11)]


def boot(x, n=20000, seed=0):
    x = np.asarray(x, dtype=float)
    m = np.random.default_rng(seed).choice(x, (n, len(x))).mean(1)
    return x.mean(), np.quantile(m, 0.025), np.quantile(m, 0.975)


def fmt(name, x, tol=1e-3):
    m, lo, hi = boot(x)
    x = np.asarray(x)
    return (f'{name:<34} mean {m:+.4f}  CI {lo:+.4f} .. {hi:+.4f}  median {np.median(x):+.4f}  '
            f'better(<-{tol:g}) {int(np.sum(x < -tol))}/{len(x)}  worse(>{tol:g}) {int(np.sum(x > tol))}/{len(x)}')


def dm2():
    print('== DM2: block rebuilds vs equal-cost polish (final merit after 4 rounds) ==')
    print(f'{"case":<8}{"start":>9}{"random":>9}{"transpl":>9}{"control":>9}{"DM1 mv":>9}  accepted moves')
    fin, moved = {}, Counter()
    for c in CASES:
        rows = [json.loads(l) for l in open(D / f'dm2-20261030/raw/{c}.jsonl')]
        h, f = rows[0], rows[-1]
        dm1 = json.loads(open(D / f'dm1-20261030/raw/{c}.jsonl').readlines()[-1])['moves']
        acc = {a: [r['best_move'] for r in rows if r['kind'] == 'round' and r['arm'] == a and r['accepted']
                   and r['incumbent_before'] - r['best'] > 1e-3] for a in ('random', 'transplant')}
        for a, ms in acc.items():
            moved.update(f'{a}:{m.split(":")[1].split("<")[0].rstrip("0123456789")}' for m in ms)
        fin[c] = dict(start=h['start_merit'], dm1=dm1, **{a: f[a] for a in ('random', 'transplant', 'control')})
        print(f'{c:<8}{h["start_merit"]:>9.4f}{f["random"]:>9.4f}{f["transplant"]:>9.4f}{f["control"]:>9.4f}{dm1:>9.4f}  '
              f'R {",".join(m.split(":")[1] for m in acc["random"]) or "-"} | '
              f'T {",".join(m.split(":")[1] for m in acc["transplant"]) or "-"}')
    for sub, cs in (('all 20', CASES), ('R4 10', CASES[:10]), ('R3 10', CASES[10:]),
                    ('start <= -0.5', [c for c in CASES if fin[c]['start'] <= -0.5]),
                    ('start > -0.5', [c for c in CASES if fin[c]['start'] > -0.5])):
        print(f'-- {sub} (n={len(cs)})')
        for a in ('random', 'transplant'):
            print('  ' + fmt(f'{a} - control', [fin[c][a] - fin[c]['control'] for c in cs]))
        print('  ' + fmt('best block arm - control', [min(fin[c]['random'], fin[c]['transplant']) - fin[c]['control'] for c in cs]))
        print('  ' + fmt('best block arm - DM1 moves', [min(fin[c]['random'], fin[c]['transplant']) - fin[c]['dm1'] for c in cs]))
        print('  ' + fmt('control - start', [fin[c]['control'] - fin[c]['start'] for c in cs]))
    best = min(min(v['random'], v['transplant'], v['control']) for v in fin.values())
    print(f'deepest final merit any arm: {best:.4f}')
    print('accepted moves gaining > 1e-3, by unit kind:', dict(moved))


def ts1():
    print('\n== TS1: typed vs positional transplant starts ==')
    print(f'{"case":<8}{"pos best":>10}{"typ best":>10}{"pos 8th":>10}{"typ 8th":>10}{"d300 med":>10}{"typ<pos":>9}{"pos<0":>7}{"typ<0":>7}')
    agg = {k: [] for k in ('best', 'eighth', 'd300', 'frac', 'd300_mean_feas')}
    ori = Counter()
    for c in CASES:
        r = json.load(open(D / f'ts1-20261030/raw/{c}.json'))
        P, T = r['arms']['positional'], r['arms']['typed']
        s = lambda rows: sorted(x['curve']['1500'] for x in rows if '1500' in x['curve'])
        sp, st = s(P), s(T)
        d = np.array([t['curve']['300'] - p['curve']['300'] for p, t in zip(P, T) if t['mapped_units'] > 0])
        both = np.array([t['curve']['300'] - p['curve']['300'] for p, t in zip(P, T)
                         if t['mapped_units'] > 0 and max(t['curve']['300'], p['curve']['300']) < 10])
        for arm, rows in (('pos', P), ('typ', T)):
            b = min((x for x in rows if '1500' in x['curve']), key=lambda x: x['curve']['1500'])
            ori[f'{arm}:{b["origin"]}'] += 1
        agg['best'].append(st[0] - sp[0]); agg['eighth'].append(st[7] - sp[7])
        agg['d300'].append(float(np.median(d))); agg['frac'].append(float(np.mean(d < 0)))
        if len(both):
            agg['d300_mean_feas'].append(float(np.mean(both)))
        print(f'{c:<8}{sp[0]:>10.4f}{st[0]:>10.4f}{sp[7]:>10.4f}{st[7]:>10.4f}{np.median(d):>10.4f}{np.mean(d < 0):>9.2f}'
              f'{sum(x < 0 for x in sp):>7}{sum(x < 0 for x in st):>7}')
    print(fmt('best@1500 typed - positional', agg['best']))
    print(fmt('8th@1500 typed - positional', agg['eighth']))
    print(fmt('median donor d@300 typed - pos', agg['d300']))
    print(fmt(f'mean d@300, both merit<10 (n={len(agg["d300_mean_feas"])})', agg['d300_mean_feas']))
    m, lo, hi = boot(agg['frac'])
    print(f'fraction of donors where typed is better at 300: mean {m:.2f} CI {lo:.2f} .. {hi:.2f}')
    print('origin of each arm\'s best start:', dict(ori))


if __name__ == '__main__':
    dm2()
    ts1()

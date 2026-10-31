"""INIT1 readout (Oct 31), PARTIAL: stage A on all 20 targets, stage B only where both arms finished.

Predeclared in fable-log Oct 30 13:05. 20 of the 40 four-hour runs hit the 4:55 Slurm limit (sacct.txt), always both
arms of a topology, so stage B covers R4 c1/c6/c8/c9 (oracle vs ctl, official seeds) and R3 c2/c4/c5/c6/c7/c10
(oracle vs the Oct 18 e4 lib-v4 runs, seeds 2026101701/02). Those topologies are the ones that did not overrun, not a
random subset.

    python init1_readout.py > data/init1-20261030/readout-partial-20261031.txt
"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

D = Path('data/init1-20261030')
CASES = [f'r4-c{c}' for c in range(1, 11)] + [f'r3-c{c}' for c in range(1, 11)]
CKPT_MIN = (15, 30, 60, 120, 240)


def boot(x, n=20000, seed=0):
    x = np.asarray(x, dtype=float)
    m = np.random.default_rng(seed).choice(x, (n, len(x))).mean(1)
    return f'mean {x.mean():+.4f}  CI {np.quantile(m, 0.025):+.4f} .. {np.quantile(m, 0.975):+.4f}  median {np.median(x):+.4f}'


def stage_a():
    print('== Stage A: every lib-v4 donor transplanted, 300 Adam steps, best 64 to 1500 (merit; lower is better) ==')
    print(f'{"case":<8}{"orc@300":>9}{"s2ft@300":>9}{"orc@1500":>9}{"s2ft@1500":>10}{"overlap":>8}  '
          'spearman(merit@300, x): loss prior hamming raw audition')
    d300, d1500, ov, rho = [], [], [], {k: [] for k in ('donor_loss', 'prior', 'hamming', 'raw_merit', 's2ft_audition')}
    for c in CASES:
        rows = json.load(open(D / f'raw/isw-{c}/sweep.json'))['rows']
        m300 = np.array([r['curve']['300'] for r in rows])
        deep = [r for r in rows if '1500' in r['curve']]
        adm = [r for r in rows if r['s2ft_admitted']]
        o300, s300 = m300.min(), min(r['curve']['300'] for r in adm)
        o1500 = min(r['curve']['1500'] for r in deep)
        a1500 = [r['curve']['1500'] for r in adm if '1500' in r['curve']]
        s1500 = min(a1500) if a1500 else np.nan
        orc16 = {r['entry'] for r in sorted(deep, key=lambda r: r['curve']['1500'])[:16]}
        o = len(orc16 & {r['entry'] for r in adm})
        d300.append(s300 - o300); ov.append(o)
        if a1500:
            d1500.append(s1500 - o1500)
        rs = []
        for k in rho:
            x = np.array([np.nan if r[k] is None else r[k] for r in rows], dtype=float)
            ok = np.isfinite(x) & np.isfinite(m300)
            v = spearmanr(x[ok], m300[ok]).statistic if ok.sum() > 10 else np.nan
            rho[k].append(v); rs.append(f'{v:+.2f}')
        print(f'{c:<8}{o300:>9.3f}{s300:>9.3f}{o1500:>9.3f}{s1500:>10.3f}{o:>8}  {" ".join(rs)}')
    print('S2fT-admitted best − oracle best @300:', boot(d300))
    print(f'S2fT-admitted best − oracle best @1500 (n={len(d1500)} with an admitted donor in the top 64):', boot(d1500))
    print(f'overlap admitted 16 ∩ oracle 16: mean {np.mean(ov):.1f}, range {min(ov)}..{max(ov)}')
    for k, v in rho.items():
        v = np.array(v, float)
        print(f'  spearman merit@300 vs {k:<14} mean {np.nanmean(v):+.2f} (range {np.nanmin(v):+.2f} .. {np.nanmax(v):+.2f})')


def best_at(r, minutes):
    """Best feasible loss with objective time <= minutes (curve = [[t_s, best], ...])."""
    c = [b for t, b in r['curve'] if t <= 60 * minutes]
    return min(c) if c else np.nan


def load(p):
    return json.load(open(p)) if p.exists() else None


def stage_b():
    print('\n== Stage B (PARTIAL): 4 h S2fTX, oracle library vs S2fT selection from lib-v4 ==')
    print(f'{"case":<8}{"oracle":>9}{"control":>9}{"delta":>9}   ' + ' '.join(f'd@{m:>3}m' for m in CKPT_MIN))
    deltas, ck = [], {m: [] for m in CKPT_MIN}
    for c in CASES:
        if c.startswith('r4'):
            pairs = [(D / f'raw/orc-{c}/result.json', D / f'raw/ctl-{c}/result.json')]
        else:
            pairs = [(D / f'raw/orc-{c}-{s}/result.json', D / f'e4-controls/e4-{c[3:]}-{s}/result.json')
                     for s in (2026101701, 2026101702)]
        runs = [(load(a), load(b)) for a, b in pairs]
        if any(a is None or b is None for a, b in runs):
            print(f'{c:<8}  incomplete (timeout)')
            continue
        o = np.mean([a['best'] for a, _ in runs]); k = np.mean([b['best'] for _, b in runs])
        deltas.append(o - k)
        dc = []
        for m in CKPT_MIN:
            v = np.mean([best_at(a, m) - best_at(b, m) for a, b in runs])
            ck[m].append(v); dc.append(f'{v:+7.3f}')
        print(f'{c:<8}{o:>9.4f}{k:>9.4f}{o - k:>+9.4f}   ' + ' '.join(dc))
    print(f'oracle − control, final (n={len(deltas)} topologies):', boot(deltas), f' better {sum(d < 0 for d in deltas)}/{len(deltas)}')
    for m in CKPT_MIN:
        x = np.array(ck[m]); x = x[np.isfinite(x)]
        print(f'  at {m:>3} min (n={len(x)}):', boot(x))


if __name__ == '__main__':
    stage_a()
    stage_b()

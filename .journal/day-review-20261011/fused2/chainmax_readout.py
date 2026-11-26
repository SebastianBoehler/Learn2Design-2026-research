"""Check A readout (Nov 26): realised vs topology-maximum series-chain length, and their association with loss.

Unit of resampling is the topology (cluster bootstrap, 4000 draws). Association only: no design here was assigned a
chain length. Long-horizon designs (INIT1, H2H, r4dff four-hour endpoints and stored R3 designs) and 1500-step finals
(PF1, PZ1, KL1 best 16 per arm) are read separately because their depth and horizon differ.

    python chainmax_readout.py data/chainmax-20261126/census-*.jsonl > data/chainmax-20261126/readout.txt
"""
import json, re, sys
from collections import defaultdict

import numpy as np

from chainmax_census import longest_chains

rng = np.random.default_rng(20261126)
B = 4000
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f) if l.startswith('{')]
topo = {r['topology_seed']: r for r in rows if r['kind'] == 'topology'}
des = [r for r in rows if r['kind'] == 'design']
for t in topo.values():  # sensitivity: junctions at any occupied cell, not only dbs cells
    t['table'] = [(*l.split('|'), tuple(e)) for l, e in zip(t['legs'], t['ends'])]
    t['lmax_any'] = longest_chains(t['table'], set(t['cells']))[0]
for r in des:
    t = topo[r['topology_seed']]
    hot = [i for i, v in enumerate(r['leg_mw']) if v > 3.0]
    r['chain3_any'] = longest_chains(t['table'], set(t['cells']), hot)[0] if hot else 0
    r['gap3'] = t['lmax'] - r['chain3']
    r['gap1'] = t['lmax'] - r['chain1']
    r['gap3_any'] = t['lmax_any'] - r['chain3_any']
LONG = ('init1', 'h2h', 'r4dff', 'designs_r3')


def ci(stat, groups):
    """Point estimate and 95 % percentile CI of stat(list of topology groups), resampling topologies."""
    keys = list(groups)
    est = stat([groups[k] for k in keys])
    bs = [stat([groups[keys[i]] for i in rng.integers(0, len(keys), len(keys))]) for _ in range(B)]
    bs = np.array([b for b in bs if np.isfinite(b)])
    return est, np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def fe_slope(gs, xk, yk='loss'):
    """Within-topology slope of y on x (topology fixed effects)."""
    xs, ys = [np.zeros(1)], [np.zeros(1)]
    for g in gs:
        x = np.array([r[xk] for r in g], float); y = np.array([r[yk] for r in g], float)
        xs.append(x - x.mean()); ys.append(y - y.mean())
    x, y = np.concatenate(xs), np.concatenate(ys)
    return float((x * y).sum() / (x * x).sum()) if xs and (x * x).sum() > 0 else np.nan


def between_slope(pts):
    x = np.array([p[0] for p in pts], float); y = np.array([p[1] for p in pts], float)
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x * x).sum()) if (x * x).sum() > 0 else np.nan


def fmt(t):
    return f'{t[0]:+.3f} (CI {t[1]:+.3f} .. {t[2]:+.3f})'


print('== topologies: longest admissible series chain (cap 8 legs) ==')
for t, r in sorted(topo.items(), key=lambda kv: kv[1]['lmax']):
    print(f"  {t:>11}  {r['topology']}  dbs {r['n_dbs']}  legs {r['n_legs']}  lmax {r['lmax']}  "
          f"max chains {r['n_max_chains']}  lmax_any {r['lmax_any']}")
lm = [r['lmax'] for r in topo.values()]
print(f"  lmax distribution: {dict(sorted(zip(*np.unique(lm, return_counts=True))))}")

for name, sel in (('long horizon (4h endpoints + stored R3)', lambda r: r['source'] in LONG),
                  ('1500-step finals (PF1/PZ1/KL1)', lambda r: r['horizon'] == '1500')):
    sub = [r for r in des if sel(r)]
    g = defaultdict(list)
    for r in sub:
        g[r['topology_seed']].append(r)
    print(f'\n== {name}: {len(sub)} designs on {len(g)} topologies ==')
    if len(g) < 3:
        continue
    for c in ('3', '1', '3_any'):
        realised = np.array([r[f'chain{c}'] for r in sub]); gap = np.array([r[f'gap{c}'] for r in sub])
        print(f'  chain{c}: realised chain mean {realised.mean():.2f}, distribution '
              f'{dict(sorted(zip(*np.unique(realised, return_counts=True))))}; gap to lmax mean {gap.mean():.2f}, '
              f'at lmax {np.mean(gap == 0):.0%}')
    best = {t: min(v, key=lambda r: r['loss']) for t, v in g.items()}
    print('  deepest design per topology:')
    for t, r in sorted(best.items(), key=lambda kv: kv[1]['loss']):
        print(f"    {t:>11} loss {r['loss']:+.3f}  {r['source']:<10} lmax {topo[t]['lmax']}  chain3 {r['chain3']}  "
              f"chain1 {r['chain1']}  any {r['chain3_any']}/{topo[t]['lmax_any']}  n3 {r['n3']}  max {r['max_mw']:.2f} MW  {r['chain3_legs']}")
    bg = np.array([r['gap3'] for r in best.values()])
    print(f'  deepest per topology: mean gap3 {bg.mean():.2f}, at lmax on {int((bg == 0).sum())}/{len(bg)}; '
          f'mean chain3 {np.mean([r["chain3"] for r in best.values()]):.2f}')
    gs = {t: v for t, v in g.items() if len(v) >= 2}
    for xk in ('chain3', 'chain1', 'chain3_any', 'gap3', 'n3'):
        print(f'  within-topology slope of loss per unit {xk}: {fmt(ci(lambda G: fe_slope(G, xk), gs))}')
    # deepest quarter vs the rest within each topology, mean difference in realised chain length
    def top_q(G, xk='chain3'):
        d = []
        for v in G:
            v = sorted(v, key=lambda r: r['loss']); k = max(1, len(v) // 4)
            if len(v) >= 4:
                d.append(np.mean([r[xk] for r in v[:k]]) - np.mean([r[xk] for r in v[k:]]))
        return float(np.mean(d)) if d else np.nan
    def level(G, lv, xk='chain3'):
        """Mean within-topology-demeaned loss of designs at one realised chain length."""
        v = [r['loss'] - np.mean([q['loss'] for q in grp]) for grp in G for r in grp if r[xk] == lv]
        return float(np.mean(v)) if v else np.nan
    for lv in sorted({r['chain3'] for r in sub}):
        n = sum(r['chain3'] == lv for r in sub)
        if n >= 5:
            print(f'  chain3 = {lv} ({n} designs): demeaned loss {fmt(ci(lambda G: level(G, lv), gs))}')
    print(f'  chain3 of deepest quarter minus rest, mean over topologies: {fmt(ci(top_q, gs))}')
    pts = {t: (topo[t]['lmax'], r['loss'], r['gap3'], topo[t]['n_dbs'], len(g[t])) for t, r in best.items()}
    print(f"  between topologies, deepest loss per unit lmax: "
          f"{fmt(ci(lambda G: between_slope([(p[0], p[1]) for p in G]), {t: p for t, p in pts.items()}))}")
    print(f"  between topologies, deepest loss per unit gap3 of that design: "
          f"{fmt(ci(lambda G: between_slope([(p[2], p[1]) for p in G]), {t: p for t, p in pts.items()}))}")
    print(f"  between topologies, deepest loss per unit dbs count: "
          f"{fmt(ci(lambda G: between_slope([(p[3], p[1]) for p in G]), pts))}")
    print(f"  between topologies, deepest loss per log2 designs stored (selection): "
          f"{fmt(ci(lambda G: between_slope([(np.log2(p[4]), p[1]) for p in G]), pts))}")
    print(f"  corr(lmax, dbs) {np.corrcoef([p[0] for p in pts.values()], [p[3] for p in pts.values()])[0, 1]:+.2f}, "
          f"corr(lmax, log2 n designs) "
          f"{np.corrcoef([p[0] for p in pts.values()], [np.log2(p[4]) for p in pts.values()])[0, 1]:+.2f}")

# Round 4 leaders (seament, official final) against topology maximum, from the H2H readout table
lead = {}
for line in open('data/h2h-20261105/readout.txt'):
    m = re.match(r'(r4-c\d+)\s+(-?\d\.\d+)', line)
    if m:
        lead[m.group(1)] = float(m.group(2))
seed = {}
for r in des:
    m = re.search(r'r4-c\d+', r['label'])
    if m and r['source'] in ('init1', 'h2h'):
        seed[m.group(0)] = r['topology_seed']
pts = {c: (topo[seed[c]]['lmax'], v) for c, v in lead.items() if c in seed}
print(f'\n== Round 4 leader (seament) final loss vs lmax, {len(pts)} topologies ==')
for c, (l, v) in sorted(pts.items(), key=lambda kv: kv[1]):
    print(f'  {c:<7} lmax {l}  leader {v:+.3f}')
print(f'  slope per unit lmax: {fmt(ci(lambda G: between_slope(G), pts))}')

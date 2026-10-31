"""LP2 (Oct 31, predeclared before any fit): can the LP1 structure prior, trained only on library starts, rank
generated (NC1 rule-built) starts by depth, so that it could steer a generator outside the library?

Starts: INIT1 stage A library transplants (labels: merit@300) and the NC1 starts, regenerated exactly from
nc_sweep.starts with their stored seeds (labels: NC1's merit@20 and @300 per start, 3 arms x 1184 per target).
Features: LP1's structure counts (single, joint, port; no donor metadata, which generated starts lack) with class
thresholds widened to 5 % of the range, because NC1 places class values 2 % inside the bounds.
Model: LP1's fixed trees, label = within-target rank percentile of merit@300 among library starts, trained on the
library starts of the other 19 targets (leave one target out); scores NC1 starts of the held-out target.
Readout per target and arm, then bootstrap 95 % CI over the 20 targets:
  rho        Spearman(score, merit@300) within the arm; audit20's Spearman (merit after 20 steps) for scale
  gain16     best merit@300 among the model's top 16 minus the expected best of 16 random starts of that arm
  enrich64   share of the model's top 64 that are in the arm's true top 64 (random: 64/1184)
  calib      mean predicted percentile of the arm's starts vs their realised percentile among the target's library
             starts (does the model know rule-built starts are worse?)
Reading: rho and gain16 clearly above 0 in each arm -> the prior transfers to generated starts and can steer a
generator (next: model-guided sampling); about 0 -> it only ranks library-like starts.

    PYTHONPATH=<differometor-fast>/src python lp2_steer.py build data/lp2-20261031/features.npz
    python lp2_steer.py readout data/lp2-20261031/features.npz > data/lp2-20261031/readout-20261031.txt
"""
import json, sys
from pathlib import Path

import numpy as np

EPS, K, TOP = 0.05, 16, 64
ARMS = ('uniform', 'skeleton', 'power')


def build(out):
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    import s2ft_base as B
    from init1_readout import CASES
    from lp1_features import SEEDS, features
    from nc_sweep import ARMS as NC_ARMS, starts
    library = B.load_library('assets/lib-v4.json')
    feats, meta = [], []
    for ci, c in enumerate(CASES):
        s = json.load(open(f'data/init1-20261030/raw/isw-{c}/sweep.json'))
        nc = json.load(open(f'data/nc1-20261031/raw/{c}.json'))
        obj = dff.make_fast_objective(SEEDS[c], kind='root', max_time=1e9)
        keys = [B.pair_key(p) for p in obj.optimization_pairs]
        lb, ub = np.asarray(obj.bounds, dtype=np.float64)
        assert keys == nc['arms']['uniform']['keys'] and nc['topology_seed'] == SEEDS[c], c
        for r in s['rows']:
            feats.append(features(B.transplant(library[r['entry']]['kv'], keys, lb, ub), keys, lb, ub, EPS))
            meta.append([ci, -1, r['curve']['20'], r['curve']['300']])
        g = nc['args']
        for arm in ARMS:
            rng = np.random.default_rng([g['seed'], g['topology_seed'], NC_ARMS.index(arm)])
            X = starts(arm, keys, lb, ub, g['n'], rng, g['margin'])
            cv = nc['arms'][arm]['curve']
            for j, x in enumerate(X):
                feats.append(features(x, keys, lb, ub, EPS))
                meta.append([ci, ARMS.index(arm), cv['20'][j], cv['300'][j]])
        print(c, flush=True)
    names = sorted({k for f in feats for k in f if k[:2] in ('s|', 'j|', 'p|')})
    F = np.array([[f.get(k, 0.0) for k in names] for f in feats])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out, F=F, names=np.array(names), meta=np.array(meta), cases=np.array(CASES))
    print(F.shape, 'written to', out)


def readout(path):
    from scipy.stats import spearmanr
    from lp1_readout import boot, model, pct
    z = np.load(path)
    F, meta = z['F'], z['meta']
    t, arm, m20, m300 = meta[:, 0].astype(int), meta[:, 1].astype(int), meta[:, 2], meta[:, 3]
    lib = arm == -1
    y = np.full(len(t), np.nan)
    for c in np.unique(t):
        y[lib & (t == c)] = pct(m300[lib & (t == c)])
    res = {a: {k: [] for k in ('rho', 'rho20', 'gain16', 'enrich64', 'pred', 'real')} for a in ARMS}
    for c in np.unique(t):
        tr = lib & (t != c)
        f = model().fit(F[tr], y[tr])
        libm = np.sort(m300[lib & (t == c)])
        for ai, a in enumerate(ARMS):
            sel = (t == c) & (arm == ai)
            sc, m, mm = f.predict(F[sel]), m300[sel], m20[sel]
            rng = np.random.default_rng(int(c) * 10 + ai)
            rand = np.mean([m[rng.choice(len(m), K, replace=False)].min() for _ in range(4000)])
            top = np.argsort(sc, kind='stable')
            r = res[a]
            r['rho'].append(spearmanr(sc, m).statistic); r['rho20'].append(spearmanr(mm, m).statistic)
            r['gain16'].append(m[top[:K]].min() - rand)
            r['enrich64'].append(len(set(top[:TOP]) & set(np.argsort(m, kind='stable')[:TOP])) / TOP)
            r['pred'].append(sc.mean()); r['real'].append(np.mean(np.searchsorted(libm, m) / len(libm)))
        print(f'target {int(c):>2}: ' + ' '.join(f'{a} rho {res[a]["rho"][-1]:+.2f} gain16 {res[a]["gain16"][-1]:+.3f}'
                                             for a in ARMS))
    print(f'\n== per arm over 20 targets (random enrich64 = {TOP / 1184:.3f}) ==')
    for a in ARMS:
        r = res[a]
        print(f'{a:<9} rho     {boot(r["rho"])}  positive on {(np.array(r["rho"]) > 0).sum()}/20')
        print(f'{"":<9} rho20   mean {np.mean(r["rho20"]):+.2f} (audit after 20 steps, for scale)')
        print(f'{"":<9} gain16  {boot(r["gain16"])}  model better on {(np.array(r["gain16"]) < 0).sum()}/20')
        print(f'{"":<9} enrich64 mean {np.mean(r["enrich64"]):.3f}')
        print(f'{"":<9} calib   predicted percentile {np.mean(r["pred"]):.2f}, realised among library {np.mean(r["real"]):.2f}')


if __name__ == '__main__':
    {'build': build, 'readout': readout}[sys.argv[1]](sys.argv[2])

"""LP1 (Oct 31, predeclared before any model was fitted): can a start prior learned on other targets pick deep starts
on an unseen target?

Data: lp1_features.py output (INIT1 stage A: 20 targets x 1184 library donors, transplanted; merit after 20 ... 300
Adam steps for all, after 1500 for the best 64). Leave one target out: models see only the other 19 targets.
Selectors, each picking 16 starts (S2fT's chain count) on the held-out target:
  random       expectation over 4000 draws of 16
  s2ft         S2fT's own admitted 16 (stored)
  donor_mean   donors ranked by their mean rank percentile on the other 19 targets (generic donor quality)
  learned      gradient-boosted trees on all features, label = within-target rank percentile of merit@300
  structure    same model on start-structure features only (single, joint and port counts; no donor metadata)
  audit20      top 16 by merit after the first 20 steps (needs 20 steps on all 1184 starts)
  hybrid       learned top 128, then top 16 of those by merit after 20 steps (about 1/9 of audit20's cost)
  oracle       top 16 by merit@300
Primary: best merit@300 among the 16 minus the oracle's (regret), mean with bootstrap 95 % CI over the 20 targets;
paired learned − s2ft, learned − random, learned − donor_mean, structure − donor_mean, hybrid − audit20.
Secondary: Spearman(prediction, merit@300) per target; overlap with the oracle 16; best merit@1500 among the 16
where any of them was continued. Effect sizes only.
Reading: learned or structure clearly better than donor_mean -> the start's structure on the target carries signal a
generator could use; learned ~ donor_mean > random -> signal is generic donor quality; all ~ random -> no static
prior, depth needs dynamics. Caveat: merit after 20 steps comes from the 300-step schedule, not a 20-step audition.

    python lp1_readout.py data/lp1-20261031/features.npz > data/lp1-20261031/readout-20261031.txt
"""
import sys

import numpy as np
from scipy.stats import rankdata, spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

K, SHORT = 16, 128


def boot(x, n=20000, seed=0):
    x = np.asarray(x, dtype=float)
    m = np.random.default_rng(seed).choice(x, (n, len(x))).mean(1)
    return f'mean {x.mean():+.4f}  CI {np.quantile(m, 0.025):+.4f} .. {np.quantile(m, 0.975):+.4f}  median {np.median(x):+.4f}'


def pct(v):
    return (rankdata(v) - 1) / (len(v) - 1)


def model():
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=40,
                                         l2_regularization=1.0, random_state=0)


def main(path):
    z = np.load(path)
    F, names, meta = z['F'], [str(n) for n in z['names']], z['meta']
    col = {n: i for i, n in enumerate(z['meta_names'])}
    t, entry, m20, m300, m1500 = (meta[:, col[k]] for k in ('target', 'entry', 'm20', 'm300', 'm1500'))
    t, entry = t.astype(int), entry.astype(int)
    adm = meta[:, col['admitted']] > 0
    y = np.empty(len(t))
    for c in np.unique(t):
        y[t == c] = pct(m300[t == c])
    struct = [i for i, n in enumerate(names) if n[:2] in ('s|', 'j|', 'p|')]
    sel_names = ('random', 's2ft', 'donor_mean', 'learned', 'structure', 'audit20', 'hybrid', 'oracle')
    reg = {k: [] for k in sel_names}; b1500 = {k: [] for k in sel_names}; ov = {k: [] for k in sel_names}
    rho = {k: [] for k in ('donor_mean', 'learned', 'structure', 'audit20')}
    print(f'{F.shape[0]} starts, {F.shape[1]} features ({len(struct)} structure)')
    for c in np.unique(t):
        te, tr = t == c, t != c
        mt, m20t, m1500t = m300[te], m20[te], m1500[te]
        best = mt.min()
        oracle = np.argsort(mt, kind='stable')[:K]
        dm_tab = {}
        for e, v in zip(entry[tr], y[tr]):
            dm_tab.setdefault(e, []).append(v)
        score = {'donor_mean': np.array([np.mean(dm_tab.get(e, [0.5])) for e in entry[te]]),
                 'learned': model().fit(F[tr], y[tr]).predict(F[te]),
                 'structure': model().fit(F[tr][:, struct], y[tr]).predict(F[te][:, struct]),
                 'audit20': m20t}
        pick = {k: np.argsort(v, kind='stable')[:K] for k, v in score.items()}
        short = np.argsort(score['learned'], kind='stable')[:SHORT]
        pick['hybrid'] = short[np.argsort(m20t[short], kind='stable')[:K]]
        pick['s2ft'] = np.flatnonzero(adm[te])
        pick['oracle'] = oracle
        rng = np.random.default_rng(int(c))
        draws = np.array([mt[rng.choice(len(mt), K, replace=False)].min() for _ in range(4000)])
        reg['random'].append(draws.mean() - best); b1500['random'].append(np.nan); ov['random'].append(K * K / len(mt))
        for k, p in pick.items():
            reg[k].append(mt[p].min() - best)
            b1500[k].append(np.nanmin(m1500t[p]) if np.isfinite(m1500t[p]).any() else np.nan)
            ov[k].append(len(set(p) & set(oracle)))
        for k in rho:
            rho[k].append(spearmanr(score[k], mt).statistic)
        print(f'target {int(c):>2}: regret ' + ' '.join(f'{k} {reg[k][-1]:.3f}' for k in sel_names[:-1]))
    print('\n== regret: best merit@300 among 16 − oracle best (lower is better) ==')
    for k in sel_names[:-1]:
        print(f'{k:<11} {boot(reg[k])}  overlap with oracle 16: {np.mean(ov[k]):.1f}')
    print('\n== paired differences in regret (negative = first is better) ==')
    for a, b in (('learned', 's2ft'), ('learned', 'random'), ('learned', 'donor_mean'), ('structure', 'donor_mean'),
                 ('structure', 'random'), ('hybrid', 'audit20'), ('donor_mean', 's2ft')):
        d = np.array(reg[a]) - np.array(reg[b])
        print(f'{a} − {b:<11} {boot(d)}  {a} better on {(d < 0).sum()}/{len(d)}')
    print('\n== Spearman(score, merit@300) per target ==')
    for k, v in rho.items():
        print(f'{k:<11} mean {np.mean(v):+.2f} (range {np.min(v):+.2f} .. {np.max(v):+.2f})')
    print('\n== best merit@1500 among the 16 (where any was continued) ==')
    for k in sel_names[1:]:
        v = np.array(b1500[k])
        print(f'{k:<11} defined on {np.isfinite(v).sum()}/20, mean {np.nanmean(v):+.3f}')


if __name__ == '__main__':
    main(sys.argv[1])

"""LP1 (Oct 31) features: every INIT1 stage A donor start, transplanted exactly as init_sweep.py did, summarised by
topology-invariant structure counts so that one model can be trained on some targets and applied to unseen ones.

Per start (bounded vector x on the target's keys) we count coordinates by group and class value:
  single   (group, property, class): e.g. boundary mirror reflectivity at wall, interior mass at 200 kg, laser at 200 W
  joint    each length key with the classes of the two mirrors it connects: (length class, end class, end class)
  ports    each boundary port as (laser on, squeezer on, port mirror class, port space class, port mass class)
plus donor metadata (S2fT's prior, donor loss, Hamming distance, exact/token fill) and the target's port letters.
Labels and selections are copied from the sweep rows. No GPU; reads only committed raw.

    PYTHONPATH=<differometor-fast>/src python lp1_features.py --out data/lp1-20261031/features.npz [--check 8]
"""
import argparse, json, re
from collections import Counter
from pathlib import Path

import numpy as np

import s2ft_base as B
from init1_readout import CASES
from skeleton_moves import COUPLER_R, kind

D = Path('data/init1-20261030/raw')
SEEDS = {f'r{r}-c{c}': int(t) for r in (3, 4)
         for c, t, _ in (l.split() for l in Path(f'r{r}cases.txt').read_text().split('\n') if l.strip())}
CKPTS = ('20', '50', '90', '150', '300')


def group(comp):
    if comp.startswith('boundary'):
        return 'port'
    if comp.startswith('center'):
        return 'center'
    return 'portmirror' if re.fullmatch(r'm\d\d(sus)?', comp) else 'cell'


def cls(k, v, lo, hi, eps=0.02):
    u = (v - lo) / (hi - lo)
    c = kind(k)
    if c == 'reflectivity':
        return 'open' if u < eps else 'wall' if u > 1 - eps else 'coupler' if abs(v - COUPLER_R) < 0.005 else 'mid'
    if c in ('tuning', 'angle'):
        return None
    return 'lo' if u < eps else 'hi' if u > 1 - eps else 'mid'


def features(x, keys, lb, ub, eps=0.02):
    f, comp_cls = Counter(), {}
    for k, v, lo, hi in zip(keys, x, lb, ub):
        c = cls(k, v, lo, hi, eps)
        if c is None:
            continue
        comp, prop = k.split('|', 1)
        if comp.startswith('['):  # tied inter-cell length pair: use the first member
            comp = comp.strip("[]").split(',')[0].strip("'")
        comp = comp.strip("'")
        f[f's|{group(comp.replace("sus", ""))}|{kind(k)}|{c}'] += 1
        comp_cls[(comp, kind(k))] = c
    for (comp, prop), c in comp_cls.items():
        if prop == 'length' and '_' in comp:
            a, b = comp.split('_')
            ends = sorted(comp_cls.get((e, 'reflectivity'), 'none') for e in (a, b))
            f[f'j|{c}|{ends[0]}|{ends[1]}'] += 1
    for (comp, prop), c in comp_cls.items():
        if prop == 'power':
            p = comp[len('boundary'):]
            sp = next((cc for (cm, pr), cc in comp_cls.items() if pr == 'length' and cm.startswith(f'm{p}_')
                       or pr == 'length' and cm.endswith(f'_m{p}')), 'none')
            f[f'p|laser{c}|sq{comp_cls.get((comp, "db"), "none")}|{comp_cls.get((f"m{p}", "reflectivity"), "none")}'
              f'|{sp}|{comp_cls.get((f"m{p}sus", "mass"), "none")}'] += 1
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--check', type=int, default=0)
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    library = B.load_library('assets/lib-v4.json')
    rows, feats = [], []
    for ci, c in enumerate(CASES):
        s = json.load(open(D / f'isw-{c}/sweep.json'))
        obj = dff.make_fast_objective(SEEDS[c], kind='root', max_time=1e9)
        keys = [B.pair_key(p) for p in obj.optimization_pairs]
        lb, ub = np.asarray(obj.bounds, dtype=np.float64)
        assert str(obj.problem_spec['params']['topology']) == s['target'] and len(keys) == s['n_keys'], c
        X = np.array([B.transplant(library[r['entry']]['kv'], keys, lb, ub) for r in s['rows']])
        if a.check:  # exactness: recompute the raw merit of the first donors and compare with the sweep
            loss, aux = jax.vmap(obj._problem.objective_function_aux)(X[:a.check])
            m = B.merit(np.asarray(loss), np.asarray(aux['is_feasible']), np.asarray(aux['penalty']))
            print(c, 'max |raw merit − sweep|', float(np.max(np.abs(m - [r['raw_merit'] for r in s['rows'][:a.check]]))))
        tcount = Counter(s['target'].split('-')[1])
        for r, x in zip(s['rows'], X):
            f = features(x, keys, lb, ub)
            f.update({'d|prior': r['prior'], 'd|donor_loss': r['donor_loss'], 'd|hamming': r['hamming'],
                      'd|exact_frac': r['exact_frac'], 'd|token_frac': r['token_frac'],
                      **{f't|{k}': v for k, v in tcount.items()}})
            feats.append(f)
            cv = r['curve']
            rows.append([ci, r['entry'], *(cv[k] for k in CKPTS), cv.get('1500', np.nan),
                         float(r['s2ft_admitted']), float(r['in_cap']),
                         np.nan if r['s2ft_audition'] is None else r['s2ft_audition']])
        print(c, len(s['rows']), 'starts', flush=True)
    names = sorted({k for f in feats for k in f})
    F = np.array([[f.get(k, 0.0) for k in names] for f in feats])
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(a.out, F=F, names=np.array(names), meta=np.array(rows),
                        meta_names=np.array(['target', 'entry', *(f'm{k}' for k in CKPTS), 'm1500', 'admitted',
                                             'in_cap', 'audition']), cases=np.array(CASES))
    print(F.shape, 'features written to', a.out)


if __name__ == '__main__':
    main()

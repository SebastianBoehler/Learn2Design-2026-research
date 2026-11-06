"""NB1 donor-only statistic (docs/research/2026-11-06-nb1-protocol.md); no optimisation. For each of the 20 targets:
project the donors (gen_sweep.project, the run's seed), then measure, in z over non-tuning keys (squared Euclidean),
the median distance from a start to its nearest projected donor over the median donor pair distance, for KL1 role
draws (each key from its role pool) and for local8 / local32 / local128 draws (stratified anchors). Same statistic
as l2d-paper pilot/nbhd/diag_offmanifold.py.
    PYTHONPATH=. ../../../.venv/bin/python nb1_diag.py [case ...] > data/nb1-diag-20261106.txt
"""
import json
from pathlib import Path

import numpy as np

import gen_sweep as G
import kl_sweep as K
import nbhd_sweep as N
import s2ft_base as B
from skeleton_moves import kind


def stat(Z, S):
    sq, ss = (Z ** 2).sum(1), (S ** 2).sum(1)
    pair = sq[:, None] + sq[None] - 2 * Z @ Z.T
    near = (ss[:, None] + sq[None] - 2 * S @ Z.T).min(1)
    return float(np.median(near) / np.median(pair[~np.eye(len(Z), dtype=bool)]))


def main(only=()):
    from dfbench.problems import UIFOProblem
    library = json.loads(Path('assets/lib-v4.json').read_text())['entries']
    rows = []
    for line in open('leonardo/pf1_cases.txt'):
        name, t = line.split()
        if only and name not in only:
            continue
        prob = UIFOProblem(size=3, n_frequencies=50, topology_seed=int(t))
        keys, target = [B.pair_key(p) for p in prob.optimization_pairs], prob.topology_string
        lb, ub = np.asarray(prob.bounds, float)
        pools_role, _, _ = K.knowledge(library, keys, target)
        P, _ = G.project(library, keys, target, pools_role, np.random.default_rng([20261106, int(t), 99]))
        tun = np.array([kind(k) == 'tuning' for k in keys])
        z = lambda X: B.bounded_to_z(np.clip(X, lb, ub), lb, ub)[:, ~tun]  # noqa: E731
        rng = np.random.default_rng(0)
        role = np.stack([p[rng.integers(len(p), size=300)] for p in pools_role], 1)
        out = dict(case=name, donors=len(P), role=stat(z(P), z(role)))
        for arm in N.M:
            out[arm] = stat(z(P), z(N.write_starts(arm, P, keys, lb, ub, 300, rng)))
        rows.append(out)
        print(' '.join(f'{k}={v:.3f}' if isinstance(v, float) else f'{k}={v}' for k, v in out.items()), flush=True)
    print('median over targets: ' + ' '.join(f'{k} {np.median([r[k] for r in rows]):.3f}'
                                               for k in ('role',) + tuple(N.M)))


if __name__ == '__main__':
    import sys
    main(tuple(sys.argv[1:]))

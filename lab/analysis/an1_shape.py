"""AN1: pooled map of endpoint spectra across topologies. Does the SHAPE of a design's 50-frequency curve
(lf_k minus its mean, so total depth is removed) tell how deep it is relative to its topology's best, and does that
transfer between topologies?

  gap      loss - best loss among the topology's atlas designs (0 = best known endpoint)
  transfer for each design, the mean gap of its k nearest shape neighbours from OTHER topologies; Spearman with its
           own gap, against a null that shuffles gaps within each topology (keeps per-topology structure).

    .venv/bin/python -m lab.analysis.an1_shape OUT.json
"""
import json
import sqlite3
import sys

import numpy as np

from lab.analysis import an1_core as C
from lab.analysis.an1_freq import ATLAS, load

VARIANTS = (("all endpoints", 0, 99.0, False), ("within 0.3 of best", 0, 0.3, False),
            ("4 h runs only", 14400, 99.0, False), ("4 h, within 0.3 of best", 14400, 0.3, False),
            ("neighbours from other campaigns", 0, 99.0, True),
            ("other campaigns, within 0.3 of best", 0, 0.3, True))


def collect(topo, budget, min_budget=0, max_gap=99.0, camp=None):
    F, gap, seed, loss, grp = [], [], [], [], []
    for s, ds in topo.items():
        b = min(d["loss"] for d in ds)
        sel = [d for d in ds if budget.get(d["design"], 0) >= min_budget and d["loss"] - b <= max_gap]
        if len(sel) < 3:
            continue
        for d in sel:
            F.append(d["lf"] - d["lf"].mean())
            gap.append(d["loss"] - b)
            seed.append(s)
            loss.append(d["loss"])
            grp.append((camp or {}).get(d["design"], ""))
    return np.array(F), np.array(gap), np.array(seed), np.array(loss), np.array(grp)


def transfer_test(F, gap, seed, grp=None, k=5, n_null=200):
    """grp: optional labels (campaign); neighbours sharing the label are excluded too."""
    D2 = ((F[:, None] - F[None]) ** 2).sum(-1)
    D2[seed[:, None] == seed[None]] = np.inf
    if grp is not None:
        D2[grp[:, None] == grp[None]] = np.inf
    nn = np.argsort(D2, 1)[:, :k]
    tr = lambda g: C.spearman(g, g[nn].mean(1))  # noqa: E731
    rng, null = np.random.default_rng(0), []
    for _ in range(n_null):
        g = gap.copy()
        for t in np.unique(seed):
            i = np.flatnonzero(seed == t)
            g[i] = g[rng.permutation(i)]
        null.append(tr(g))
    return tr(gap), [float(np.percentile(null, q)) for q in (2.5, 50, 97.5)]


def main(out):
    topo, hz = load()
    con = sqlite3.connect(ATLAS)
    budget = dict(con.execute("select design, max(budget) from runs where design is not null group by design"))
    camp = dict(con.execute("select design, min(campaign) from runs where design is not null group by design"))
    F, gap, seed, loss, _ = collect(topo, budget)
    xy, ev = C.pca(F)
    _, _, Vt = np.linalg.svd(F - F.mean(0), full_matrices=False)
    variants = []
    for name, mb, mg, xc in VARIANTS:
        f, g, s, _, c = collect(topo, budget, mb, mg, camp)
        obs, null = transfer_test(f, g, s, c if xc else None)
        variants.append(dict(name=name, n=len(g), topologies=len(np.unique(s)), rho=obs, null=null))
    res = dict(n=len(gap), topologies=len(topo), hz=hz.tolist(), explained=ev.tolist(), pc_axes=Vt[:2].tolist(),
               pc_gap_spearman=[C.spearman(xy[:, j], gap) for j in range(2)], transfer=variants,
               points=[dict(seed=int(a), gap=float(g), loss=float(l), xy=p.tolist())
                       for a, g, l, p in zip(seed, gap, loss, xy)])
    open(out, "w").write(json.dumps(res))
    print(json.dumps({k: v for k, v in res.items() if k not in ("points", "hz", "pc_axes")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])

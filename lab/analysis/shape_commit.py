"""Offline check for "shapepick": at S2fTX's commit, does AN1's spectral-shape predictor (mean gap-to-best of the 5
nearest 50-frequency shapes from OTHER topologies, lab/analysis/an1_shape.py) pick the committed row that lies in the
case's eventually-deepest valley more often than the loss ranking does?

Committed rows come from recorded runs (lab/analysis/commit_valleys.py); their 50-frequency curves are computed on CPU
with lab/atlas/physics.py into a separate cache (data/lab/analysis/shape-commit/), never into the atlas. Reference
shapes are the Nov 29 atlas (an1_freq.load), which predates every recorded run. Valleys: `lab basins` share criterion.

    .venv/bin/python -m lab.analysis.shape_commit OUT.json BATCH [BATCH ...]
"""
import json
import sys

import numpy as np

from lab.agentkit import basins as BS
from lab.agentkit import design as D
from lab.agentkit import paths as P
from lab.analysis import commit_valleys as CV
from lab.analysis.an1_freq import load
from lab.atlas import physics as PH

CACHE = P.DATA / "analysis" / "shape-commit"
K = 5


def committed(batches):
    """[(run id, case, seed, [x of committed rows], [merit], final x)]"""
    out = []
    for b, k, case, seed, r, c in CV.runs(batches):
        lb, ub = D.bounds(seed)
        rows = np.flatnonzero(np.asarray(c["live"][0], bool))
        X = lb + (ub - lb) * CV.sigmoid(np.asarray(c["z"][0], float)[rows])
        out.append((f"{b}/{k}", case, seed, [[float(v) for v in x] for x in X],
                    np.asarray(c["merit"][0], float)[rows].tolist(), r["best_bounded"], r.get("best")))
    return out


def predictor():
    topo, _ = load()
    F, gap, seed = [], [], []
    for s, ds in topo.items():
        b = min(d["loss"] for d in ds)
        for d in ds:
            F.append(d["lf"] - d["lf"].mean()); gap.append(d["loss"] - b); seed.append(int(s))
    F, gap, seed = np.array(F), np.array(gap), np.array(seed)

    def predict(lf, s):
        f = np.asarray(lf, float); f = f - f.mean()
        d2 = ((F - f) ** 2).sum(1)
        d2[seed == int(s)] = np.inf
        return float(gap[np.argsort(d2)[:K]].mean())
    return predict, len(F), len(np.unique(seed))


def main(out, batches):
    runs = committed(batches)
    todo, ids = [], {}
    for rid, case, seed, X, _, _, _ in runs:
        for i, x in enumerate(X):
            e = dict(topology_seed=seed, x=x)
            ids[(rid, i)] = D.diag_key(e)
            todo.append(dict(design=ids[(rid, i)], topology_seed=seed, x=x))
    have = PH.read_cache(CACHE)[0]
    PH.compute(CACHE, [t for t in todo if t["design"] not in have])
    phys = PH.read_cache(CACHE)[0]
    predict, n_ref, n_topo = predictor()
    # deepest known valley per case: the best final design among these runs (as commit_valleys)
    deepest = {}
    for rid, case, seed, X, m, fx, best in runs:
        if best is not None and (case not in deepest or best < deepest[case][1]):
            deepest[case] = (fx, best, seed)
    rows = []
    for rid, case, seed, X, m, fx, best in runs:
        dd = BS._diag(dict(topology_seed=seed, x=deepest[case][0]))
        fd = BS._diag(dict(topology_seed=seed, x=fx))
        diags = [BS._diag(dict(topology_seed=seed, x=x)) for x in X]
        pred = [predict(phys[ids[(rid, i)]]["lf"], seed) if ids[(rid, i)] in phys else None for i in range(len(X))]
        if any(p is None for p in pred) or any(g is None for g in diags):
            continue
        in_deep = [bool(CV.same(g, dd)) for g in diags]
        in_final = [bool(CV.same(g, fd)) for g in diags]
        lead_loss, lead_shape = int(np.argmin(m)), int(np.argmin(pred))
        rk = np.argsort(np.argsort(m)) + np.argsort(np.argsort(pred))
        lead_both = int(np.argmin(rk + 1e-6 * np.asarray(m)))
        rows.append(dict(run=rid, case=case, merits=m, predicted_gap=pred, in_deepest=in_deep, in_final=in_final,
                         loss_pick=lead_loss, shape_pick=lead_shape, rank_sum_pick=lead_both,
                         informative=any(in_deep) and not all(in_deep)))
    inf = [r for r in rows if r["informative"]]
    hit = lambda key, rs, lab="in_deepest": sum(r[lab][r[key]] for r in rs)  # noqa: E731
    summary = dict(runs=len(rows), reference_designs=n_ref, reference_topologies=n_topo,
                   deepest_among_committed=sum(any(r["in_deepest"]) for r in rows),
                   informative_runs=len(inf),
                   deepest_valley_hit=dict(loss=hit("loss_pick", inf), shape=hit("shape_pick", inf),
                                           rank_sum=hit("rank_sum_pick", inf),
                                           chance=float(sum(np.mean(r["in_deepest"]) for r in inf))),
                   final_valley_hit_all_runs=dict(loss=hit("loss_pick", rows, "in_final"),
                                                  shape=hit("shape_pick", rows, "in_final")),
                   spearman_pred_vs_merit=float(np.nanmean([_sp(r["predicted_gap"], r["merits"]) for r in rows])))
    P.DATA.joinpath("analysis").mkdir(exist_ok=True)
    open(out, "w").write(json.dumps(dict(summary=summary, rows=rows), indent=1))
    print(json.dumps(summary, indent=1))


def _sp(a, b):
    a, b = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 and np.std(a) and np.std(b) else np.nan


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

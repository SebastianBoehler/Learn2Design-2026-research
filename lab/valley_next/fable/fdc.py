"""Landscape microscope: is there large-scale structure that a start model could learn?

For each topology of the 192-lane batch, in chart coordinates:
  * fitness-distance correlation of endpoints: Spearman of a lane's final depth with its distance to
    the best lane's endpoint (a funnel gives a clear positive value);
  * how far lanes travel, and how close two lanes ever end (duplicates would make clustering useful);
  * a nearest-neighbour predictor of a lane's depth from its start, leave-one-out: the ceiling for any
    surrogate or resampling scheme that works on start coordinates;
  * the same predictor on the lanes' coordinates at the 2,000-query cut for lanes cut there.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.fdc --out OUT.json RESULT_JSON [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley.chart import Chart
from lab.valley.evaluator import make_objective
from lab.valley.starts import make_starts
from lab.valley_next.fable.lanestats import spearman

CAP = 5.


def pairwise(points):
    sq = np.sum(points ** 2, axis=1)
    return np.sqrt(np.maximum(sq[:, None] + sq[None, :] - 2 * points @ points.T, 0.))


def knn_spearman(points, target, k=5):
    """Leave-one-out: predict each lane's target as the mean over its k nearest other lanes."""
    d = pairwise(points)
    np.fill_diagonal(d, np.inf)
    nearest = np.argsort(d, axis=1)[:, :k]
    return spearman(target[nearest].mean(axis=1), target)


def analyse(path, library):
    result = json.loads(path.read_text())
    obj, _ = make_objective(result["topology_seed"], "difo", 50, None, None, 1.)
    chart = Chart(obj.optimization_pairs, obj.bounds, float(result["config"]["beamsplitter_gamma"]))
    starts, lineage, _ = make_starts(library, result["topology"], obj.optimization_pairs, obj.bounds,
                                     len(result["lanes"]), not result["config"]["allow_target_donor"])
    assert [d["donor"] for d in lineage] == [d["donor"] for d in result["donors"]], "start lineage differs from the run"
    y0 = chart.inverse(starts)
    lanes = result["lanes"]
    has = np.array([e["best_bounded"] is not None for e in lanes])
    depth = np.array([min(e["best_loss"], CAP) if e["best_loss"] is not None else CAP for e in lanes])
    end = np.stack([chart.inverse(np.asarray(e["best_bounded"] if e["best_bounded"] is not None else e["final_bounded"]))
                    for e in lanes])
    long = np.array([e["queries"] >= 16000 for e in lanes]) & has
    short = ~long & has
    best = int(np.flatnonzero(long)[np.argmin(depth[long])])
    d_end = pairwise(end[long])
    np.fill_diagonal(d_end, np.inf)
    typical = float(np.median(d_end[np.isfinite(d_end)]))
    return dict(
        run=f"{path.parent.parent.name}/{path.parent.name}", dimension=int(end.shape[1]),
        endpoint_fdc_long=spearman(np.linalg.norm(end[long] - end[best], axis=1)[depth[long] > depth[best]],
                                   depth[long][depth[long] > depth[best]]),
        travel_median=float(np.median(np.linalg.norm(end[long] - y0[long], axis=1))),
        start_spacing_median=float(np.median(pairwise(y0)[np.triu_indices(len(y0), 1)])),
        endpoint_spacing_median=typical, endpoint_nearest_pair=float(d_end.min()),
        endpoint_nearest_over_typical=float(d_end.min() / typical),
        start_knn_vs_depth_at_cut=knn_spearman(y0[short], depth[short]),   # lanes cut at 2,000: depth there
        start_knn_vs_final_long=knn_spearman(y0[long], depth[long]),
        state_at_cut_knn_vs_depth_at_cut=knn_spearman(end[short], depth[short]),
        endpoint_knn_vs_final_long=knn_spearman(end[long], depth[long]))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--library", type=Path, default=Path(".journal/day-review-20261011/fused2/data/assets/lib-v6.json"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("results", nargs="+", type=Path)
    a = p.parse_args(argv)
    rows = []
    for path in a.results:
        rows.append(analyse(path, a.library))
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}), flush=True)
    keys = [k for k, v in rows[0].items() if isinstance(v, float)]
    summary = {k: float(np.mean([r[k] for r in rows if r[k] is not None])) for k in keys}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(summary=summary, runs=rows), indent=1))
    print("mean", json.dumps({k: round(v, 3) for k, v in summary.items()}))


if __name__ == "__main__":
    main()

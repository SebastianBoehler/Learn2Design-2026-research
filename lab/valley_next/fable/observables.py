"""Microscope in observable space: do lanes with similar port-power patterns reach similar depth?

Raw chart distance is dominated by flat directions (a fifth of the curvature spectrum lies below 1e-6),
so it cannot show landscape structure. The 139 port powers are gauge-free observables. For each lane
this compares the log power pattern of its start and of its endpoint with the lane's depth:
nearest-neighbour prediction (leave-one-out Spearman) and fitness-distance correlation to the best lane.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.observables --out OUT.json RESULT_JSON [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley.starts import make_starts
from lab.valley_next.fable.exact import Oracle
from lab.valley_next.fable.fdc import CAP, knn_spearman
from lab.valley_next.fable.lanestats import spearman


def power_pattern(oracle, ys):
    ratios = np.vstack([oracle.values(ys[i:i + 4])[1] for i in range(0, len(ys), 4)])
    return np.log10(np.clip(ratios, 1e-12, 1e6))


def analyse(path, library):
    result = json.loads(path.read_text())
    oracle = Oracle(result["topology_seed"], "difo", float(result["config"]["beamsplitter_gamma"]))
    starts, _, _ = make_starts(library, result["topology"], oracle.obj.optimization_pairs, oracle.obj.bounds,
                               len(result["lanes"]), not result["config"]["allow_target_donor"])
    lanes = result["lanes"]
    has = np.array([e["best_bounded"] is not None for e in lanes])
    depth = np.array([min(e["best_loss"], CAP) if e["best_loss"] is not None else CAP for e in lanes])
    long = np.array([e["queries"] >= 16000 for e in lanes]) & has
    start_pattern = power_pattern(oracle, oracle.to_chart(starts))
    end_pattern = power_pattern(oracle, np.stack([oracle.to_chart(e["best_bounded"]) for e, h in zip(lanes, has) if h]))
    end_depth, end_long = depth[has], long[has]
    best = int(np.flatnonzero(end_long)[np.argmin(end_depth[end_long])])
    others = end_long & (end_depth > end_depth[best])
    at_limit = (end_pattern >= np.log10(1 - 1e-3)).sum(axis=1)
    hot = (end_pattern >= -1).sum(axis=1)  # ports within a factor 10 of their limit
    return dict(run=f"{path.parent.parent.name}/{path.parent.name}", ports=int(end_pattern.shape[1]),
                start_pattern_knn_vs_depth_all=knn_spearman(start_pattern[has], end_depth),
                start_pattern_knn_vs_final_long=knn_spearman(start_pattern[long], depth[long]),
                end_pattern_knn_vs_final_long=knn_spearman(end_pattern[end_long], end_depth[end_long]),
                end_pattern_fdc_long=spearman(np.linalg.norm(end_pattern[others] - end_pattern[best], axis=1), end_depth[others]),
                depth_vs_ports_at_limit_long=spearman(-at_limit[end_long], end_depth[end_long]),
                depth_vs_ports_within_10x_long=spearman(-hot[end_long], end_depth[end_long]),
                start_ports_over_limit_vs_depth_all=spearman((start_pattern[has] > 0).sum(axis=1), end_depth))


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

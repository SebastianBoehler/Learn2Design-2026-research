"""Exact KKT diagnosis of many saved designs: run bests, or lanes of one run spread over depth.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.survey --out OUT.json RESULT_JSON [...]
  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.survey --spread 8 --out OUT.json RESULT_JSON
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.exact import Oracle
from lab.valley_next.fable.polish import diagnose, linearise


def spread_lanes(result, count):
    """Lanes with a feasible best, evenly spaced in rank from deepest to shallowest."""
    lanes = sorted((e for e in result["lanes"] if e["best_bounded"] is not None), key=lambda e: e["best_loss"])
    picks = np.unique(np.linspace(0, len(lanes) - 1, count).round().astype(int))
    return [lanes[i] for i in picks]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--spread", type=int, default=0, help="diagnose this many lanes per run instead of its best")
    p.add_argument("--width", type=float, default=.05)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("results", nargs="+", type=Path)
    a = p.parse_args(argv)
    rows = []
    for path in a.results:
        result = json.loads(path.read_text())
        oracle = Oracle(result["topology_seed"], "difo", float(result["config"]["beamsplitter_gamma"]))
        designs = ([dict(lane=None, queries=None, state="best", best_loss=result["best"], best_bounded=result["best_bounded"])]
                   if not a.spread else spread_lanes(result, a.spread))
        for entry in designs:
            state = linearise(oracle, oracle.to_chart(entry["best_bounded"]), a.width)
            report = diagnose(state)
            ratio = state["ratio"]
            report.update(run=f"{path.parent.parent.name}/{path.parent.name}", lane=entry["lane"], lane_queries=entry["queries"],
                          lane_state=entry["state"], saved_loss=entry["best_loss"], dimension=oracle.dimension,
                          ports=len(ratio), ports_within={f"1e{e}": int(np.sum(ratio >= 1 - 10. ** e)) for e in (-9, -6, -3, -1)},
                          multiplier_sum=float(np.sum(report["multipliers"])))
            rows.append(report)
            print(report["run"], entry["lane"], round(entry["best_loss"], 4), "ports within 1e-6:", report["ports_within"]["1e-6"],
                  "rank", report["active_rank"], "lam sum", round(report["multiplier_sum"], 3),
                  "kkt", f"{report['kkt_residual_relative']:.1e}", "left", f"{report['newton_decrement_by_stiffness']['>=1e-3']:.1e}",
                  "eig max", f"{report['eig_abs_max']:.1e}", flush=True)
            a.out.parent.mkdir(parents=True, exist_ok=True)
            a.out.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()

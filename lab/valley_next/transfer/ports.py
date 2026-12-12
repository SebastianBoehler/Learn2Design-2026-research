"""Do the loss shelves of donor-free lanes correspond to the number of port powers at their limit?

For every lane of a run that received at least ``--min-queries`` queries, evaluate its best design once
on CPU difo and record the sensitivity loss and the pattern of port power over limit. One process,
batches of 4 rows; no optimisation.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.transfer.ports --out OUT_DIR RESULT_JSON [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.exact import Oracle

AT_LIMIT = 1 - 1e-3  # power ratio counted as "at the limit"
LEVELS = ((-np.inf, -0.3, "deep"), (-0.3, 0.05, "low"), (0.05, 0.25, "shelf 0.1"), (0.25, 0.5, "shelf 0.4"),
          (0.5, np.inf, "above"))


def level(loss):
    return next(name for lo, hi, name in LEVELS if lo <= loss < hi)


def read(path, min_queries):
    result = json.loads(path.read_text())
    lanes = [e for e in result["lanes"] if e["best_bounded"] is not None and e["best_loss"] is not None
             and e["queries"] >= min_queries]
    oracle = Oracle(result["topology_seed"], "difo", float(result["config"]["beamsplitter_gamma"]))
    ys = np.stack([oracle.to_chart(e["best_bounded"]) for e in lanes])
    ratios = np.vstack([oracle.values(ys[i:i + 4])[1] for i in range(0, len(ys), 4)])
    log_ratio = np.log10(np.clip(ratios, 1e-12, 1e6))
    rows = []
    for e, r in zip(lanes, log_ratio):
        rows.append(dict(lane=e["lane"], queries=e["queries"], loss=e["best_loss"], level=level(e["best_loss"]),
                         at_limit=int((r >= np.log10(AT_LIMIT)).sum()), within_2x=int((r >= np.log10(0.5)).sum()),
                         within_10x=int((r >= -1).sum()), over_limit=int((r > 1e-6).sum()),
                         headroom_dex=float(-r[r < 0].sum())))
    return result, rows, log_ratio


def summarise(rows):
    out = {}
    for _, _, name in LEVELS:
        group = [r for r in rows if r["level"] == name]
        if group:
            out[name] = {"lanes": len(group)} | {
                key: [float(np.quantile([g[key] for g in group], q)) for q in (0.1, 0.5, 0.9)]
                for key in ("at_limit", "within_2x", "within_10x")}
    return out


def spearman(a, b):
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)
    return float(np.corrcoef(rank(np.asarray(a)), rank(np.asarray(b)))[0, 1])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--min-queries", type=int, default=1000)
    p.add_argument("results", nargs="+", type=Path)
    a = p.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    for path in a.results:
        result, rows, log_ratio = read(path, a.min_queries)
        run = f"{path.parent.parent.name}__{path.parent.name}"
        loss = [r["loss"] for r in rows]
        report = dict(run=run, starts=result["config"].get("starts") or "donors", ports=int(log_ratio.shape[1]),
                      min_queries=a.min_queries, at_limit_ratio=AT_LIMIT, lanes=len(rows),
                      spearman_loss_vs_at_limit=spearman(loss, [r["at_limit"] for r in rows]),
                      spearman_loss_vs_within_2x=spearman(loss, [r["within_2x"] for r in rows]),
                      spearman_loss_vs_within_10x=spearman(loss, [r["within_10x"] for r in rows]),
                      by_level=summarise(rows), rows=rows)
        (a.out / f"ports-{run}.json").write_text(json.dumps(report, indent=1))
        np.savez_compressed(a.out / f"ports-{run}.npz", log10_ratio=log_ratio.astype(np.float32),
                            lane=np.array([r["lane"] for r in rows]), loss=np.array(loss))
        print(run, report["starts"], "lanes", len(rows), "rho(loss, at limit)",
              round(report["spearman_loss_vs_at_limit"], 2), json.dumps(report["by_level"]), flush=True)


if __name__ == "__main__":
    main()

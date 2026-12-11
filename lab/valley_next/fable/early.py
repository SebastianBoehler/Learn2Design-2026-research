"""Which early lane statistic predicts the lane's final depth best?

The stock schedule ranks lanes by best feasible loss. This compares it, at fixed lane queries, with
statistics that are available at the same time: the lowest penalised loss seen (feasible or not), the
incumbent's penalised loss, the trust radius and the recent acceptance rate. The read is the Spearman
correlation with the lane's final best feasible loss among lanes that ran long, and the final-loss
regret of keeping the top k by each statistic.

  .venv/bin/python -m lab.valley_next.fable.early --cache CACHE --out OUT.json BATCH_DIR [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.fable.cache import RunLog
from lab.valley_next.fable.lanestats import spearman

QUERIES = (250, 500, 1000, 2000)
CAP = 5.


def features(lane, q):
    m = lane["n"] <= q
    loss = np.where(np.isfinite(lane["loss"][m]), lane["loss"][m], np.inf)
    feasible = np.where(lane["feas"][m] & np.isfinite(lane["sens"][m]), lane["sens"][m], np.inf)
    moved = (lane["kind"][m] == 0) | (lane["acc"][m] == 1)
    trial = lane["kind"][m] == 1
    recent = lane["acc"][m][trial][-200:]
    return dict(best_feasible=min(float(feasible.min()), CAP), best_penalised=min(float(loss.min()), CAP),
                incumbent_penalised=min(float(loss[moved][-1]), CAP), log_radius=float(np.log10(max(lane["radius"][m][-1], 1e-300))),
                recent_acceptance=-float(np.mean(recent == 1)) if len(recent) else 0.)


def analyse(run, cache):
    log = RunLog(run, cache)
    lanes = sorted(log.bounds)
    length = {k: int(log.lane(k)["n"][-1]) for k in lanes}
    long_lanes = [k for k in lanes if length[k] >= .5 * max(length.values())]
    final = np.array([log.best_at(k, 10 ** 9) for k in long_lanes])
    out = dict(run=f"{log.run.parent.name}/{log.run.name}", long_lanes=len(long_lanes), by_queries=[])
    for q in QUERIES:
        if min(length.values()) < q:
            continue
        table = {k: features(log.lane(k), q) for k in lanes}
        row = dict(queries=q, spearman={}, regret_top12={}, regret_top24={})
        for name in next(iter(table.values())):
            row["spearman"][name] = spearman([table[k][name] for k in long_lanes], final)
            order = sorted(lanes, key=lambda k: (table[k][name], k))
            for count, key in ((12, "regret_top12"), (24, "regret_top24")):
                kept = [k for k in order[:count] if k in long_lanes]
                row[key][name] = float(min(log.best_at(k, 10 ** 9) for k in kept) - final.min()) if kept else None
        out["by_queries"].append(row)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("batches", nargs="+", type=Path)
    a = p.parse_args(argv)
    out = {}
    for batch in a.batches:
        rows = [analyse(run, a.cache) for run in sorted(batch.iterdir()) if (run / "result.json").exists()]
        summary = []
        for i, q in enumerate(r["queries"] for r in rows[0]["by_queries"]):
            cells = [r["by_queries"][i] for r in rows]
            mean = lambda key, name: float(np.mean([c[key][name] for c in cells if c[key][name] is not None]))
            summary.append(dict(queries=q, **{key: {name: round(mean(key, name), 4) for name in cells[0][key]}
                                              for key in ("spearman", "regret_top12", "regret_top24")}))
            print(batch.name, json.dumps(summary[-1]), flush=True)
        out[batch.name] = dict(summary=summary, runs=rows)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

"""K1 per-cell readout from query logs (docs/research/2026-12-12-k1-protocol.md, "Readouts").

Primary: best feasible loss at job end. Descriptive: first passage, per-lane depth quartiles and
feasibility at query 1. Usage: python -m lab.valley_next.k1.readout CASE CELL=BATCH [CELL=BATCH ...]
"""
from __future__ import annotations

import gzip
import json
import math
import sys
from pathlib import Path

RAW = Path(".journal/day-review-20261011/fused2/data/lab/raw")
QS = (100, 250, 500, 1000, 2000)
LEVELS = (0.0, -0.5, -0.9)


def lane_traces(path: Path) -> dict[int, list[tuple[int, float | None]]]:
    """Per lane: (lane query count, feasible sensitivity or None) in log order, full-fidelity rows only."""
    out: dict[int, list[tuple[int, float | None]]] = {}
    with gzip.open(path, "rt") as f:
        for line in f:
            r = json.loads(line)
            if r.get("fidelity", "full") != "full" or r.get("query") is None:
                continue
            s = r["sensitivity"] if r.get("feasible") else None
            out.setdefault(r["lane"], []).append((r["lane_queries"], s))
    return out


def best_within(trace, q):
    vals = [s for n, s in trace if n <= q and s is not None and math.isfinite(s)]
    return min(vals) if vals else None


def quartiles(vals, n):
    """Quartiles over n funded lanes; missing (no feasible point) lanes rank last."""
    xs = sorted(vals) + [None] * (n - len(vals))
    if not xs:
        return []
    return [xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))] for p in (0.25, 0.5, 0.75)]


def cell(case_dir: Path) -> dict:
    traces = lane_traces(case_dir / "queries.jsonl.gz")
    funded = {q: [t for t in traces.values() if t and t[-1][0] >= q] for q in QS}
    first = {q: {lv: sum(1 for t in funded[q] if (b := best_within(t, q)) is not None and b < lv)
                 for lv in LEVELS} for q in QS}
    best = [best_within(t, 10**9) for t in traces.values()]
    best = [b for b in best if b is not None]
    feas1 = sum(1 for t in traces.values() if t and t[0][1] is not None)
    depth = {q: quartiles([b for t in funded[q] if (b := best_within(t, q)) is not None], len(funded[q]))
             for q in (500, 2000)}
    return {"lanes": len(traces), "rows": sum(map(len, traces.values())), "best": min(best) if best else None,
            "feasible_q1": feas1, "funded": {q: len(funded[q]) for q in QS}, "first_passage": first,
            "depth": depth}


def fmt(x):
    return "n/r" if x is None else f"{x:+.3f}"


def main(argv):
    case, pairs = argv[0], [a.split("=", 1) for a in argv[1:]]
    res = {}
    for name, batch in pairs:
        dirs = sorted((RAW / batch).glob(f"{case}-s*/"))
        res[name] = cell(dirs[0]) if dirs else None
    print(f"{'cell':6} {'batch':14} {'rows':>6} {'best':>7} {'feas@1':>6}  first passage <0/<-0.5/<-0.9 at q=500|1000|2000"
          "   depth Q1/med/Q3 @2000")
    for (name, batch) in pairs:
        r = res[name]
        if r is None:
            print(f"{name:6} {batch:14} missing")
            continue
        fp = " | ".join("/".join(str(r["first_passage"][q][lv]) for lv in LEVELS) + f" of {r['funded'][q]}"
                        for q in (500, 1000, 2000))
        print(f"{name:6} {batch:14} {r['rows']:6d} {fmt(r['best']):>7} {r['feasible_q1']:6d}  {fp}   "
              + "/".join(fmt(x) for x in r["depth"][2000]))
    return res


if __name__ == "__main__":
    main(sys.argv[1:])

"""Do donor lanes keep the donor's pattern of coordinates on box faces?

Rebuilds the donor starts of a run from the library (no evaluator) and compares, per property, the face
of each coordinate at the start with its face in the lane's best design. A coordinate is on a face
when its normalised value (log scale for length and mass) is within ``EDGE`` of 0 or 1.

  .venv/bin/python -m lab.valley_next.transfer.inherit --out OUT.json DONOR_RESULT_JSON [...]
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

import numpy as np

from lab.valley.starts import make_starts
from lab.valley_next.transfer.boxfaces import BOX, EDGE, unit

LIBRARY = Path(".journal/day-review-20261011/fused2/data/assets/lib-v6.json")
WIDE = {**BOX, "angle": (-360., 360.), "tuning": (-360., 360.)}


def faces(values, prop):
    u = unit(values, prop)
    return np.where(u < EDGE, -1, np.where(u > 1 - EDGE, 1, 0))


def analyse(path, library, min_queries):
    result = json.loads(path.read_text())
    keys = result["optimization_keys"]
    pairs = [tuple(ast.literal_eval(part) for part in key.split("|")) for key in keys]
    props = ["length" if "length" in key else key.split("|")[-1].strip("'") for key in keys]
    limits = np.array([WIDE[p] for p in props]).T
    starts, lineage, receipt = make_starts(library, result["topology"], pairs, limits, len(result["lanes"]))
    if lineage != result["donors"] or receipt["sha256"] != result["library"]["sha256"]:
        raise ValueError(f"{path}: rebuilt donors do not match the run's lineage")
    rows = [(e["lane"], e["best_bounded"]) for e in result["lanes"]
            if e["best_bounded"] is not None and e["queries"] >= min_queries]
    lane = np.array([r[0] for r in rows])
    end = np.array([r[1] for r in rows])
    table = {}
    for prop in ("reflectivity", "mass", "length"):
        cols = np.array([p == prop for p in props])
        a, b = faces(np.clip(starts[lane][:, cols], *BOX[prop]), prop), faces(end[:, cols], prop)
        table[prop] = dict(coordinates=int(cols.sum()), start_on_face=float(np.mean(a != 0)),
                           end_on_face=float(np.mean(b != 0)),
                           start_face_kept=float(np.mean(b[a != 0] == a[a != 0])),
                           end_face_from_start=float(np.mean(a[b != 0] == b[b != 0])))
    return dict(run=f"{path.parent.parent.name}/{path.parent.name}", lanes=len(rows), min_queries=min_queries,
                edge=EDGE, by_property=table)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--library", type=Path, default=LIBRARY)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--min-queries", type=int, default=4000)
    p.add_argument("results", nargs="+", type=Path)
    a = p.parse_args(argv)
    rows = [analyse(path, a.library, a.min_queries) for path in a.results]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r["run"], r["lanes"], json.dumps({k: {m: round(v, 2) for m, v in t.items()}
                                               for k, t in r["by_property"].items()}))


if __name__ == "__main__":
    main()

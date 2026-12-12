"""Share of a lane's best design that sits on a face of the parameter box, by property and loss level.

Reads result.json only. A coordinate counts as on a face when its normalised value u (log scale for
length, mass and power) is below ``EDGE`` or above ``1 - EDGE``.

  .venv/bin/python -m lab.valley_next.transfer.boxfaces --out OUT.json RESULT_JSON [...]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from lab.valley_next.transfer.staircase import LEVELS, level

EDGE = 0.01
BOX = dict(reflectivity=(0., 1.), length=(0.1, 4000.), mass=(0.01, 200.), power=(1e-6, 200.), db=(0., 10.))
LOG = ("length", "mass")


def unit(values, prop):
    lo, hi = BOX[prop]
    if prop in LOG:
        return (np.log(values) - np.log(lo)) / (np.log(hi) - np.log(lo))
    return (values - lo) / (hi - lo)


def analyse(path, min_queries):
    result = json.loads(path.read_text())
    props = [key.split("|")[-1].strip("'[] ").split("'")[-1] if "length" not in key else "length"
             for key in result["optimization_keys"]]
    lanes = [e for e in result["lanes"] if e["best_bounded"] is not None and e["best_loss"] is not None
             and e["queries"] >= min_queries]
    x = np.array([e["best_bounded"] for e in lanes])
    names = [level(e["best_loss"]) for e in lanes]
    table = {}
    for _, _, name in LEVELS:
        rows = x[[n == name for n in names]]
        if len(rows):
            table[name] = dict(lanes=int(len(rows)))
            for prop in BOX:
                u = unit(rows[:, [p == prop for p in props]], prop)
                table[name][prop] = dict(low=float(np.mean(u < EDGE)), high=float(np.mean(u > 1 - EDGE)))
    return dict(run=f"{path.parent.parent.name}/{path.parent.name}", starts=result["config"].get("starts") or "donors",
                min_queries=min_queries, edge=EDGE, coordinates={p: props.count(p) for p in BOX}, by_level=table)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--min-queries", type=int, default=2000)
    p.add_argument("results", nargs="+", type=Path)
    a = p.parse_args(argv)
    rows = [analyse(path, a.min_queries) for path in a.results]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(rows, indent=1))
    for r in rows:
        for name, t in r["by_level"].items():
            print(r["run"], r["starts"], name, t["lanes"],
                  " ".join(f"{k} {t[k]['low']:.2f}/{t[k]['high']:.2f}" for k in BOX))


if __name__ == "__main__":
    main()

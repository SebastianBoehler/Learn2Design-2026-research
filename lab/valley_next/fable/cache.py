"""Turn lab/valley query logs into compact per-run arrays.

A 4-h difo run logs about 2M rows (120 MB gzip). Every analysis in this package reads the same
few columns, so they are parsed once into an .npz (rows sorted by lane, then by lane query).

  .venv/bin/python -m lab.valley_next.fable.cache --cache CACHE_DIR --workers 4 RUN_DIR [RUN_DIR ...]
"""
from __future__ import annotations

import argparse
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

KINDS = {"start": 0, "trial": 1, "roughness": 2}
NAN = float("nan")


def parse(lines):
    """Columns of the scored rows of an iterable of JSON log lines."""
    cols = dict(lane=[], n=[], kind=[], t=[], loss=[], sens=[], pen=[], feas=[], acc=[], rho=[], radius=[])
    for line in lines:
        r = json.loads(line)
        if not r["scored"]:
            continue
        cols["lane"].append(r["lane"])
        cols["n"].append(r["lane_queries"])
        cols["kind"].append(KINDS[r["phase"]])
        cols["t"].append(r["objective_seconds"])
        cols["loss"].append(NAN if r["loss"] is None else r["loss"])
        cols["sens"].append(NAN if r["sensitivity"] is None else r["sensitivity"])
        cols["pen"].append(NAN if r["penalty"] is None else r["penalty"])
        cols["feas"].append(bool(r["feasible"]))
        cols["acc"].append(-1 if r["accepted"] is None else int(r["accepted"]))
        cols["rho"].append(NAN if r["rho"] is None else r["rho"])
        cols["radius"].append(r["radius"])
    types = dict(lane=np.int16, n=np.int32, kind=np.int8, t=np.float32, feas=bool, acc=np.int8)
    out = {k: np.asarray(v, dtype=types.get(k, np.float64)) for k, v in cols.items()}
    order = np.lexsort((out["n"], out["lane"]))
    return {k: v[order] for k, v in out.items()}


def cache_path(run, cache):
    run = Path(run)
    return Path(cache) / f"{run.parent.name}__{run.name}.npz"


def build(run, cache):
    run, target = Path(run), cache_path(run, cache)
    if target.exists():
        return target
    path = run / "queries.jsonl.gz"
    with (gzip.open(path, "rt") if path.exists() else open(run / "queries.jsonl")) as handle:
        cols = parse(handle)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp.npz")
    np.savez(tmp, **cols)
    tmp.rename(target)
    return target


class RunLog:
    """One run: result.json plus the cached columns, with per-lane slices."""

    def __init__(self, run, cache):
        self.run = Path(run)
        self.result = json.loads((self.run / "result.json").read_text())
        data = np.load(build(run, cache))
        self.cols = {k: data[k] for k in data.files}
        lanes, first = np.unique(self.cols["lane"], return_index=True)
        self.bounds = dict(zip(lanes.tolist(), zip(first.tolist(), [*first[1:].tolist(), len(self.cols["lane"])])))

    def lane(self, number):
        a, b = self.bounds[number]
        return {k: v[a:b] for k, v in self.cols.items()}

    def best_curve(self, number):
        """Lane query counts and the running best feasible sensitivity loss (inf before the first)."""
        lane = self.lane(number)
        feasible = np.where(lane["feas"] & np.isfinite(lane["sens"]), lane["sens"], np.inf)
        return lane["n"], np.minimum.accumulate(feasible)

    def best_at(self, number, queries):
        n, best = self.best_curve(number)
        i = np.searchsorted(n, queries, side="right") - 1
        return float(best[i]) if i >= 0 else float("inf")

    def events(self, phase):
        return [e for e in self.result["phase_log"] if e["phase"] == phase]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("runs", nargs="+", type=Path)
    a = p.parse_args(argv)
    with ProcessPoolExecutor(a.workers) as pool:
        for path in pool.map(build, a.runs, [a.cache] * len(a.runs)):
            print(path, flush=True)


if __name__ == "__main__":
    main()

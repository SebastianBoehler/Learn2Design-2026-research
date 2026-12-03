"""Freeze and stock-score matched geometry-selected slates from two archives."""

import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import numpy as np
from dfbench.problems import UIFOProblem
from scipy.special import logit

from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / name) for name in ("routes", "protected-selection")]
from score_routes import measure, read, sha
from shadow import physical_features

SOURCES = ("commit", "endpoint")
CASES = ("c2", "c8", "c9")


def vector_key(row):
    return hashlib.sha256(np.asarray(row["x"], dtype="<f8").tobytes()).hexdigest()


def select(pool, anchor, problem):
    bounds = np.asarray(problem.bounds)
    x = np.asarray([anchor["x"]] + [row["x"] for row in pool])
    lo, hi = bounds
    assert np.isfinite(x).all() and (lo <= x).all() and (x <= hi).all()
    z = logit(np.clip((x - lo) / (hi - lo), 1e-12, 1 - 1e-12))
    features = physical_features(z, problem.optimization_pairs, bounds)
    assert np.isfinite(features).all()
    separation = np.linalg.norm(features[1:] - features[0], axis=1)
    selected = []
    for _ in range(4):
        index = int(separation.argmax())
        assert separation[index] > 0
        selected.append(pool[index])
        separation = np.minimum(separation, np.linalg.norm(features[1:] - features[index + 1], axis=1))
        separation[index] = -np.inf
    return selected


def freeze(archive):
    panel = {}
    for case in CASES:
        cfg = read(HERE.parent / "routes" / f"{case}.json")
        seed = cfg["topology_seed"]
        p = UIFOProblem(size=3, topology_seed=seed)
        assert p.topology_string == cfg["topology"]
        rows = [r for r in archive if r["topology_seed"] == seed]
        finals = [r for r in rows if r["kind"] == "final"]
        anchor = min(finals, key=lambda r: (r["loss"], r["label"]))
        excluded = {vector_key(r) for r in finals}
        slates, sizes = {}, {}
        for source in SOURCES:
            pool = {}
            for row in sorted(rows, key=lambda r: r["label"]):
                key = vector_key(row)
                if row["kind"] == source and key not in excluded:
                    pool.setdefault(key, row)
            sizes[source] = len(pool)
            slates[source] = [dict(r, vector_sha256=vector_key(r))
                              for r in select(list(pool.values()), anchor, p)]
        panel[case] = dict(seed=seed, anchor=anchor, slates=slates, source_sizes=sizes)
    return panel


def score(slate):
    p = UIFOProblem(size=3, topology_seed=slate["seed"])
    anchor = measure(p, slate["anchor"]["x"])
    assert anchor["feasible"] and abs(anchor["loss"] - slate["anchor"]["loss"]) <= 1e-4
    arms = {}
    for source, rows in slate["slates"].items():
        scored = []
        for row in rows:
            stock = measure(p, row["x"])
            overlap = float(np.minimum(anchor["hard_share"], stock["hard_share"]).sum())
            scored.append(dict(label=row["label"], vector_sha256=row["vector_sha256"],
                               loss=stock["loss"], feasible=stock["feasible"], overlap=overlap))
        feasible = [r for r in scored if r["feasible"]]
        different = [r for r in feasible if r["overlap"] < .5]
        arms[source] = dict(feasible=len(feasible), min_loss=min((r["loss"] for r in feasible), default=None),
                            low_overlap=len(different),
                            near_anchor=sum(r["loss"] <= anchor["loss"] + .10 for r in different),
                            rows=scored)
    return dict(anchor_loss=anchor["loss"], arms=arms)


def main():
    jax.config.update("jax_enable_x64", True)
    source = CAMPAIGN_DATA / "an1-20261201/points-r4.jsonl"
    archive = list(map(json.loads, source.read_bytes().splitlines()))
    began = time.monotonic()
    panel = freeze(archive)
    plan = HERE / "slates.json"
    write_json_durable_no_clobber(plan, dict(archive_sha256=sha(source), protocol_sha256=sha(HERE / "protocol.md"),
                                           runner_sha256=sha(Path(__file__)), panel=panel))
    results = {}
    for case, slate in panel.items():
        results[case] = score(slate)
        print(case, {name: {k: v for k, v in stats.items() if k != "rows"}
                     for name, stats in results[case]["arms"].items()}, flush=True)
    write_json_durable_no_clobber(HERE / "readout.json",
                                 dict(slates_sha256=sha(plan), stock_calls=27, updates=0,
                                      seconds=time.monotonic() - began, results=results))


if __name__ == "__main__":
    main()

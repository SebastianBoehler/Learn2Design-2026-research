"""Rescore each saved lane endpoint using the stock 50-frequency Objective."""
from __future__ import annotations

import argparse
from collections import defaultdict
import gc
import json
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import jax
import jax.numpy as jnp
import numpy as np

from lab.valley.evaluator import chunk_limit, make_objective
from lab.valley.runner import scalar
from lab.valley.starts import pair_key


def score_group(seed, results, chunk):
    obj, identity = make_objective(seed, "reference", nfreq=50)
    keys = list(map(pair_key, obj.optimization_pairs))
    vectors, endpoints = {}, []
    bounds = np.asarray(obj.bounds)
    for path, result in results:
        if result["topology"] != obj._problem.topology_string or result["optimization_keys"] != keys:
            raise ValueError(f"{path}: topology or optimization parameter order differs from stock 50")
        for lane in result["lanes"]:
            for kind in ("final", "best"):
                bounded = lane[f"{kind}_bounded"]
                if bounded is None:
                    continue
                x = np.asarray(bounded, dtype=np.float64)
                if (x.shape != (obj.n_params,) or not np.isfinite(x).all() or
                        (x < bounds[0]).any() or (x > bounds[1]).any()):
                    raise ValueError(f"{path}: lane {lane['lane']} {kind} violates the stock 50 parameter bounds")
                key = x.tobytes()
                vectors.setdefault(key, x)
                endpoints.append((key, dict(result=str(path.resolve()), lane=lane["lane"], endpoint=kind,
                                             saved_loss=lane[f"{kind}_loss"],
                                             saved_fidelity=lane.get("fidelity", "full"))))
    obj.start_logging()
    scores = {}
    design_keys = list(vectors)
    for i in range(0, len(design_keys), chunk):
        subset = design_keys[i:i + chunk]
        samples = jnp.asarray(np.stack([vectors[key] for key in subset]))
        loss, aux = jax.block_until_ready(obj.vmap_value_aux(samples))
        for key, ft, f, penalty, feasible in zip(
            subset, loss, aux["sensitivity_loss"], aux["penalty"], aux["is_feasible"], strict=True
        ):
            scores[key] = dict(loss=scalar(ft), sensitivity_loss=scalar(f), penalty=scalar(penalty),
                               feasible=bool(feasible))
    if obj.eval_count != len(vectors):
        raise RuntimeError("reference evaluator did not log all unique designs")
    return dict(topology_seed=seed, topology=obj._problem.topology_string, objective=identity,
                scored_designs=obj.eval_count, endpoints=[{**endpoint, **scores[key]} for key, endpoint in endpoints])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results", type=Path, nargs="+")
    p.add_argument("--chunk", type=int, default=1)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    max_chunk = chunk_limit()
    if not 1 <= a.chunk <= max_chunk:
        p.error(f"chunk must be between 1 and {max_chunk}")
    if a.out.exists():
        p.error(f"{a.out} already exists")
    groups = defaultdict(list)
    for path in a.results:
        result = json.loads(path.read_text())
        groups[result["topology_seed"]].append((path, result))
    scored = []
    for seed, results in groups.items():
        scored.append(score_group(seed, results, a.chunk))
        jax.clear_caches()
        gc.collect()
    with a.out.open("x") as handle:
        json.dump({"evaluator": "stock dfbench UIFO, 50 frequencies", "groups": scored}, handle, allow_nan=False)
    print(json.dumps(dict(output=str(a.out), scored_designs=sum(group["scored_designs"] for group in scored),
                          endpoints=sum(len(group["endpoints"]) for group in scored))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

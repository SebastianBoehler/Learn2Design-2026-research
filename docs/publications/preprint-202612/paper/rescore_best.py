"""Rescore each run's reported best design on the stock 50-frequency reference evaluator (CPU is fine).

Run from the repository root after analysis.py:
  JAX_PLATFORMS=cpu .venv/bin/python docs/publications/preprint-202612/paper/rescore_best.py
Writes rescore-best.json beside this file: per run, the saved best (our solver) and the reference loss and
feasibility of the same bounded design. One reference objective per topology; one evaluation per run.
"""
import gc
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.getcwd())
import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

from lab.valley.evaluator import make_objective  # noqa: E402
from lab.valley.starts import pair_key  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
ARMS = ["uniform-96-branch", "uniform-192-branch", "uniform-192-trim", "uniform-768-trim", "uniform-768-branch", "donor-192-halving",
        "donor-192-branch", "uniform-192-branch-repeat", "donor-192-halving-repeat", "uniform-192-halving",
        "donor-48-halving", "boundary-768-trim", "program-768-trim"]


def main():
    N = json.load(open(os.path.join(HERE, "numbers.json")))
    out_path = os.path.join(HERE, "rescore-best.json")
    done = json.load(open(out_path)) if os.path.exists(out_path) else {}
    groups = defaultdict(list)
    for arm in ARMS:
        for case, run in N["runs"].get(arm, {}).items():
            tag = f"{run['batch']}/{run['key']}"
            if tag not in done:
                groups[run["topology_seed"]].append((arm, case, tag))
    for seed, items in groups.items():
        obj, _ = make_objective(seed, "reference", nfreq=50)
        keys = list(map(pair_key, obj.optimization_pairs))
        obj.start_logging()
        for arm, case, tag in items:
            r = json.load(open(f"{RAW}/{tag}/result.json"))
            if r["optimization_keys"] != keys:
                raise ValueError(f"{tag}: parameter order differs from the reference objective")
            x = jnp.asarray(np.asarray(r["best_bounded"], dtype=np.float64)[None])
            loss, aux = jax.block_until_ready(obj.vmap_value_aux(x))
            done[tag] = dict(arm=arm, case=case, saved=r["best"], reference=float(aux["sensitivity_loss"][0]),
                             feasible=bool(aux["is_feasible"][0]), penalty=float(aux["penalty"][0]))
            print(tag, f"{r['best']:+.5f} -> {done[tag]['reference']:+.5f}", done[tag]["feasible"], flush=True)
            json.dump(done, open(out_path, "w"), indent=1)
        del obj
        jax.clear_caches()
        gc.collect()
    d = [abs(v["saved"] - v["reference"]) for v in done.values()]
    print(f"{len(d)} runs; max |saved - reference| = {max(d):.2e}; infeasible on reference: "
          f"{sum(not v['feasible'] for v in done.values())}")


if __name__ == "__main__":
    main()

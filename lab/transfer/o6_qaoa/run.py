"""Runner: one arm on one test graph at one depth with one optimizer seed -> result.json.

    .venv/bin/python -m lab.transfer.o6_qaoa.run --arm library --depth 8 --test-index 3 \
        --seed 1 --library <archive.jsonl> --budget 16000 --out <dir>/result.json

The test graph is `test_specs(test_count)[test_index]` (seed range disjoint from the archive).
Graph identity (spec) and optimizer seed are separate fields. Output: best loss and ratio,
dense curve [(time, evals, best loss)] for post-hoc lock thresholds, stage summary.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys

import jax

from .arms import ARMS, PipelineConfig, load_library, run_arm
from .instances import instance, test_specs
from .qaoa import use_float64

NEEDS_LIBRARY = ("library", "shuffled", "median")


def add_run_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--depth", type=int, required=True)
    p.add_argument("--test-count", type=int, default=24)
    p.add_argument("--library", default=None)
    p.add_argument("--budget", type=int, default=16_000)
    p.add_argument("--pool", type=int, default=48)
    p.add_argument("--lr", type=float, default=PipelineConfig.lr)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=ARMS, required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--test-index", type=int)
    g.add_argument("--instance", help="explicit spec, e.g. u3r:n=14:s=100001")
    p.add_argument("--seed", type=int, required=True, help="optimizer seed")
    p.add_argument("--out", required=True)
    add_run_args(p)
    a = p.parse_args(argv)
    use_float64()
    spec = a.instance or test_specs(a.test_count)[a.test_index]
    inst = instance(spec)
    donors = []
    if a.arm in NEEDS_LIBRARY:
        if not a.library:
            p.error(f"--library is required for arm {a.arm}")
        donors = load_library(a.library, a.depth, exclude_spec=spec)
    cfg = PipelineConfig(budget=a.budget, pool=a.pool, lr=a.lr)
    result = run_arm(a.arm, inst, a.depth, cfg, a.seed, donors)
    result.update({
        "instance": spec, "n": inst["n"], "depth": a.depth, "maxcut": inst["maxcut"],
        "test_index": a.test_index, "edges_sha256": hashlib.sha256(json.dumps(inst["edges"]).encode()).hexdigest()[:16],
        "library_path": a.library, "library_sha256": _sha(a.library) if a.library else None,
        "donor_sizes": sorted({d["n"] for d in donors}),
        "host": platform.node(), "jax_backend": jax.default_backend(),
    })
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out + ".tmp", "w") as f:
        json.dump(result, f)
    os.replace(a.out + ".tmp", a.out)
    print(f"{a.arm} {spec} p={a.depth} seed={a.seed} ratio={result['best_ratio']:.5f} "
          f"evals={result['evaluations']:.0f} wall={result['wall_s']:.0f}s", flush=True)
    return 0


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


if __name__ == "__main__":
    sys.exit(main())

"""Archive factory: solve archive graphs without donors and append angle vectors to JSONL.

    .venv/bin/python -m lab.transfer.o6_qaoa.factory --depth 8 --count 48 --start 0 \
        --shard-size 12 --budget 32000 --out <archive-p8-shard0.jsonl>

Each archive graph (sizes cycling 12-18, archive seed range) is solved by the `restarts`
pipeline (random starts only) with an optimizer seed separate from the graph seed. One JSON
line per (graph, depth): spec, n, depth, loss, ratio, x, evaluations, wall time. Every
design is stored (no quality filter). Resumable; concatenate shards to form the library.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

from .arms import PipelineConfig, run_arm
from .instances import archive_specs, instance
from .qaoa import use_float64

FACTORY_SEED0 = 7_000_000  # optimizer seeds, disjoint from runner seeds


def done_keys(path: str) -> set[tuple[str, int]]:
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {(r["spec"], r["depth"]) for r in map(json.loads, filter(str.strip, f))}


def main(argv=None) -> int:
    pa = argparse.ArgumentParser()
    pa.add_argument("--depth", type=int, required=True)
    pa.add_argument("--count", type=int, default=48)
    pa.add_argument("--start", type=int, default=0)
    pa.add_argument("--shard-size", type=int, default=None)
    pa.add_argument("--budget", type=int, default=32_000)
    pa.add_argument("--lr", type=float, default=PipelineConfig.lr)
    pa.add_argument("--sizes", default=None, help="only these n, e.g. 12 (smoke runs)")
    pa.add_argument("--out", required=True)
    a = pa.parse_args(argv)
    use_float64()
    specs = archive_specs(a.count)
    stop = len(specs) if a.shard_size is None else min(len(specs), a.start + a.shard_size)
    cfg = PipelineConfig(budget=a.budget, lr=a.lr)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    have = done_keys(a.out)
    sizes = None if a.sizes is None else {int(s) for s in a.sizes.split(",")}
    for idx in range(a.start, stop):
        spec = specs[idx]
        if (spec, a.depth) in have or (sizes and instance(spec)["n"] not in sizes):
            continue
        t = time.time()
        inst = instance(spec)
        r = run_arm("restarts", inst, a.depth, cfg, seed=FACTORY_SEED0 + 100 * idx + a.depth)
        row = {"spec": spec, "index": idx, "n": inst["n"], "depth": a.depth, "maxcut": inst["maxcut"],
               "loss": r["best_loss"], "ratio": r["best_ratio"], "evaluations": r["evaluations"],
               "seed": r["seed"], "wall_s": time.time() - t, "source": "factory:restarts", "x": r["best_x"]}
        with open(a.out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{idx} {spec} p={a.depth} ratio={row['ratio']:.5f} {row['wall_s']:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Run a shard of (arm, test instance, optimizer seed) cells in one process.

    .venv-o3/bin/python -m lab.transfer.o3_pytheus.shard --arms cold,restarts,library,shuffled \
        --test-indices 0-3 --seeds 0-4 --library <archive.jsonl> --budget 100000 --out-root <dir>

Writes <out-root>/<arm>/t<index>/s<seed>/result.json, skipping cells that already have
one (resumable after preemption). One process shares the JAX compile across cells.
Cells are ordered seed-major so a partial shard still covers every arm.
"""

from __future__ import annotations

import argparse
import os
import sys
import time

from . import run
from .objective import use_float64


def parse_range(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            out.extend(range(int(lo), int(hi) + 1))
        else:
            out.append(int(part))
    return out


def cell_path(root: str, arm: str, index: int, seed: int) -> str:
    return os.path.join(root, arm, f"t{index:02d}", f"s{seed}", "result.json")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--arms", default="cold,restarts,library,shuffled")
    p.add_argument("--test-indices", required=True)
    p.add_argument("--seeds", required=True)
    p.add_argument("--library", required=True)
    p.add_argument("--out-root", required=True)
    p.add_argument("--n", type=int, default=8)
    p.add_argument("--d", type=int, default=3)
    p.add_argument("--test-count", type=int, default=24)
    p.add_argument("--budget", type=int, default=100_000)
    p.add_argument("--threshold", type=float, default=0.999)
    a = p.parse_args(argv)
    use_float64()
    arms = a.arms.split(",")
    t_start = time.time()
    for seed in parse_range(a.seeds):
        for index in parse_range(a.test_indices):
            for arm in arms:
                out = cell_path(a.out_root, arm, index, seed)
                if os.path.exists(out):
                    continue
                run.main(["--arm", arm, "--n", str(a.n), "--d", str(a.d), "--test-index", str(index),
                          "--test-count", str(a.test_count), "--seed", str(seed),
                          "--library", a.library, "--budget", str(a.budget),
                          "--threshold", str(a.threshold), "--out", out])
    print(f"shard done in {time.time() - t_start:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

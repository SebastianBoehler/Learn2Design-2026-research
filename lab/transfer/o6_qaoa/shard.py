"""Run a shard of (arm, test graph, optimizer seed) cells at one depth in one process.

    .venv/bin/python -m lab.transfer.o6_qaoa.shard --depth 8 --arms cold,restarts,library,shuffled,interp,median \
        --test-indices 0 --seeds 0-4 --library <archive.jsonl> --out-root <dir>

Writes <out-root>/p<depth>/<arm>/t<index>/s<seed>/result.json, skipping cells that already
have one (resumable after preemption). One process shares the JAX compiles across cells.
Cells are ordered seed-major so a partial shard still covers every arm.
"""

from __future__ import annotations

import argparse
import os
import sys
import time

from . import run
from .arms import ARMS
from .qaoa import use_float64


def parse_range(text: str) -> list[int]:
    out = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            out.extend(range(int(lo), int(hi) + 1))
        else:
            out.append(int(part))
    return out


def cell_path(root: str, depth: int, arm: str, index: int, seed: int) -> str:
    return os.path.join(root, f"p{depth}", arm, f"t{index:02d}", f"s{seed}", "result.json")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--arms", default=",".join(ARMS))
    p.add_argument("--test-indices", required=True)
    p.add_argument("--seeds", required=True)
    p.add_argument("--out-root", required=True)
    run.add_run_args(p)
    a = p.parse_args(argv)
    use_float64()
    passthrough = [f"--depth={a.depth}", f"--test-count={a.test_count}", f"--budget={a.budget}",
                   f"--pool={a.pool}", f"--lr={a.lr}"] + ([f"--library={a.library}"] if a.library else [])
    t_start = time.time()
    for seed in parse_range(a.seeds):
        for index in parse_range(a.test_indices):
            for arm in a.arms.split(","):
                out = cell_path(a.out_root, a.depth, arm, index, seed)
                if os.path.exists(out):
                    continue
                run.main(["--arm", arm, "--test-index", str(index), "--seed", str(seed), "--out", out, *passthrough])
    print(f"shard done in {time.time() - t_start:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

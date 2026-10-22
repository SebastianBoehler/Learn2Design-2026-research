"""Run a shard of (arm, test instance, optimizer seed) cells in one process.

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.shard --arms cold,restarts,library,shuffled \
        --test-indices 0 --seeds 0-4 --library <archive.jsonl> --displaced --out-root <dir>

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
    p.add_argument("--out-root", required=True)
    run.add_run_args(p)
    a, _ = p.parse_known_args(argv)
    use_float64()
    passthrough = [f"--test-count={a.test_count}", f"--max-donor-loss={a.max_donor_loss}",
                   f"--budget={a.budget}", f"--pool={a.pool}", f"--modes={a.modes}",
                   f"--cutoff={a.cutoff}", f"--lam={a.lam}", f"--p-min={a.p_min}",
                   f"--leak-w={a.leak_w}"] + (["--displaced"] if a.displaced else []) + (["--depth"] if a.depth else [])
    if a.library:
        passthrough.append(f"--library={a.library}")
    t_start = time.time()
    for seed in parse_range(a.seeds):
        for index in parse_range(a.test_indices):
            for arm in a.arms.split(","):
                out = cell_path(a.out_root, arm, index, seed)
                if os.path.exists(out):
                    continue
                run.main(["--arm", arm, "--test-index", str(index), "--seed", str(seed),
                          "--out", out, *passthrough])
    print(f"shard done in {time.time() - t_start:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

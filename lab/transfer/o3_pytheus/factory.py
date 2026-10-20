"""Archive factory: solve archive instances without donors and append weights to JSONL.

    .venv-o3/bin/python -m lab.transfer.o3_pytheus.factory --n 8 --d 3 \
        --count 48 --start 0 --shard-size 12 --budget 200000 --out <archive.jsonl>

Each archive instance is solved by the `restarts` pipeline (random starts only,
no donors) with an optimizer seed separate from the instance seed. One JSON line
per instance: spec, n, d, fidelity, weights, evaluations, wall time, inspection.
Shards append to their own file; concatenate shards to form the library.
"""

from __future__ import annotations

import argparse
import json
import sys
import time

from .arms import PipelineConfig, run_arm
from .inspect_design import inspect
from .instances import archive_specs, num_kets, target_state
from .objective import Vocabulary, use_float64

FACTORY_SEED0 = 7_000_000  # optimizer seeds, disjoint from runner seeds


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=8)
    p.add_argument("--d", type=int, default=3)
    p.add_argument("--count", type=int, default=48, help="archive size (spec list length)")
    p.add_argument("--start", type=int, default=0, help="first spec index of this shard")
    p.add_argument("--shard-size", type=int, default=None)
    p.add_argument("--budget", type=int, default=200_000)
    p.add_argument("--stop-at", type=float, default=0.99999)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    use_float64()
    vocab = Vocabulary(a.n, a.d)
    specs = archive_specs(vocab, a.count)
    stop = len(specs) if a.shard_size is None else min(len(specs), a.start + a.shard_size)
    cfg = PipelineConfig(budget=a.budget, stop_at=a.stop_at)
    for idx in range(a.start, stop):
        spec = specs[idx]
        target = target_state(vocab, spec)
        t = time.time()
        r = run_arm("restarts", vocab, target, cfg, seed=FACTORY_SEED0 + idx)
        row = {
            "spec": spec, "index": idx, "n": a.n, "d": a.d, "num_kets": num_kets(target),
            "fidelity": r["best_fidelity"], "evaluations": r["evaluations"], "seed": r["seed"],
            "wall_s": time.time() - t, "source": "factory:restarts",
            "inspection": inspect(vocab, r["best_weights"], target, independent=False),
            "weights": r["best_weights"],
        }
        with open(a.out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{idx} {spec} F={row['fidelity']:.6f} evals={row['evaluations']} "
              f"{row['wall_s']:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

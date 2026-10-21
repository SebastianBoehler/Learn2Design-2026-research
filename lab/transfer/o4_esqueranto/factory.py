"""Archive factory: solve archive instances without donors and append designs to JSONL.

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.factory --count 48 --start 0 \
        --shard-size 12 --budget 48000 --out <archive-shard0.jsonl>

Each archive instance (mixed family, archive seed range) is solved by the `restarts`
pipeline (random starts only, no donors) with an optimizer seed separate from the
instance seed. One JSON line per instance: spec, loss, fidelity, probability, x,
evaluations, wall time, inspection (fidelity gate). Shards append to their own file and
skip instances already present (resumable); concatenate shards to form the library.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

from .arms import PipelineConfig, run_arm
from .inspect_design import inspect
from .instances import archive_specs, pattern_of, target_state
from .landscape import add_template_args, template_from
from .objective import use_float64

FACTORY_SEED0 = 7_000_000  # optimizer seeds, disjoint from runner seeds


def done_specs(path: str) -> set[str]:
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {json.loads(line)["spec"] for line in f if line.strip()}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--count", type=int, default=48)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--shard-size", type=int, default=None)
    p.add_argument("--budget", type=int, default=48_000)
    p.add_argument("--out", required=True)
    add_template_args(p)
    a = p.parse_args(argv)
    use_float64()
    tpl = template_from(a)
    specs = archive_specs(a.count)
    stop = len(specs) if a.shard_size is None else min(len(specs), a.start + a.shard_size)
    cfg = PipelineConfig(budget=a.budget)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    have = done_specs(a.out)
    for idx in range(a.start, stop):
        spec = specs[idx]
        if spec in have:
            continue
        t = time.time()
        r = run_arm("restarts", tpl, pattern_of(spec), target_state(tpl, spec), cfg, seed=FACTORY_SEED0 + idx)
        ins = inspect(tpl, r["best_x"], spec, seed=idx)
        row = {"spec": spec, "index": idx, "template_dim": tpl.dim, "loss": r["best_loss"],
               "fidelity": ins["fidelity"], "prob": ins["prob"], "evaluations": r["evaluations"],
               "seed": r["seed"], "wall_s": time.time() - t, "source": "factory:restarts",
               "inspection": ins, "x": r["best_x"]}
        with open(a.out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{idx} {spec} loss={row['loss']:.3e} F={row['fidelity']:.5f} P={row['prob']:.1e} "
              f"faithful={ins['faithful']} {row['wall_s']:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

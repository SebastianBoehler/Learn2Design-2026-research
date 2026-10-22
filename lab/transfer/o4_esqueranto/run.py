"""Runner: one arm on one test instance with one optimizer seed -> result.json.

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.run --arm library --test-index 3 \
        --seed 1 --library <archive.jsonl> --budget 24000 --displaced --out <dir>/result.json

The test instance is `test_specs(test_count)[test_index]` (seed range disjoint from the
archive). Instance identity (spec) and optimizer seed are separate fields. Output: best
loss, dense curve [(time, evals, best loss)] for post-hoc thresholds, stage summary and
the fidelity-gate inspection of the best design.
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
from .inspect_design import inspect
from .instances import pattern_of, target_state, test_specs
from .landscape import add_template_args, template_from
from .objective import use_float64


def add_run_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--test-count", type=int, default=24)
    p.add_argument("--library", default=None)
    p.add_argument("--max-donor-loss", type=float, default=0.05)
    p.add_argument("--budget", type=int, default=24_000)
    p.add_argument("--pool", type=int, default=48)
    p.add_argument("--depth", action="store_true", help="depth stages (commit at 0.33, leader + annealing copy at 0.75)")
    add_template_args(p)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=ARMS, required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--test-index", type=int)
    g.add_argument("--instance", help="explicit spec, e.g. gkp:d=0.450:n=3,3")
    p.add_argument("--seed", type=int, required=True, help="optimizer seed")
    p.add_argument("--out", required=True)
    add_run_args(p)
    a = p.parse_args(argv)
    use_float64()
    tpl = template_from(a)
    spec = a.instance or test_specs(a.test_count)[a.test_index]
    target = target_state(tpl, spec)
    donors = []
    if a.arm in ("library", "shuffled"):
        if not a.library:
            p.error("--library is required for library arms")
        donors = load_library(a.library, tpl, exclude_spec=spec, max_loss=a.max_donor_loss)
    cfg = PipelineConfig(budget=a.budget, pool=a.pool, depth=a.depth)
    result = run_arm(a.arm, tpl, pattern_of(spec), target, cfg, a.seed, donors)
    result.update({
        "instance": spec, "kind": spec.split(":")[0], "test_index": a.test_index,
        "template": {"modes": tpl.modes, "cutoff": tpl.cutoff, "displaced": tpl.displaced,
                     "lam": tpl.lam, "p_min": tpl.p_min, "leak_w": tpl.leak_w, "leak_max": tpl.leak_max},
        "target_sha256": hashlib.sha256(target.tobytes()).hexdigest()[:16],
        "library_path": a.library, "library_sha256": _sha(a.library) if a.library else None,
        "inspection": inspect(tpl, result["best_x"], spec, seed=a.seed),
        "host": platform.node(), "jax_backend": jax.default_backend(),
    })
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(result, f)
    print(f"{a.arm} {spec} seed={a.seed} loss={result['best_loss']:.3e} "
          f"F={result['inspection']['fidelity']:.5f} evals={result['evaluations']} "
          f"wall={result['wall_s']:.0f}s", flush=True)
    return 0


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


if __name__ == "__main__":
    sys.exit(main())

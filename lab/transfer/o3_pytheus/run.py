"""Runner: one arm on one test instance with one optimizer seed -> result.json.

    .venv-o3/bin/python -m lab.transfer.o3_pytheus.run --arm library --test-index 3 \
        --seed 11 --library <archive.jsonl> --budget 200000 --out <dir>/result.json

The test instance is `test_specs(vocab, test_count)[test_index]` (seed range disjoint
from the archive). Topology/instance identity (spec) and optimizer seed are separate
fields. Output: best fidelity, curve [(time, evals, best)], evaluation count, time and
evaluations to threshold, stage summary, inspection of the best design.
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
from .instances import num_kets, target_state, test_specs
from .objective import Vocabulary, use_float64


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=ARMS, required=True)
    p.add_argument("--n", type=int, default=8)
    p.add_argument("--d", type=int, default=3)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--test-index", type=int)
    g.add_argument("--instance", help="explicit spec, e.g. ghz or planted:k=4:seed=9")
    p.add_argument("--test-count", type=int, default=24)
    p.add_argument("--seed", type=int, required=True, help="optimizer seed")
    p.add_argument("--library", default=None)
    p.add_argument("--min-donor-fidelity", type=float, default=0.99)
    p.add_argument("--budget", type=int, default=100_000)
    p.add_argument("--threshold", type=float, default=0.999)
    p.add_argument("--pool", type=int, default=48)
    p.add_argument("--audition", type=int, default=16)
    p.add_argument("--keep", type=int, default=4)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    use_float64()

    vocab = Vocabulary(a.n, a.d)
    spec = a.instance or test_specs(vocab, a.test_count)[a.test_index]
    target = target_state(vocab, spec)
    donors = []
    if a.arm in ("library", "shuffled"):
        if not a.library:
            p.error("--library is required for library arms")
        donors = load_library(a.library, vocab, exclude_spec=spec, min_fidelity=a.min_donor_fidelity)
    cfg = PipelineConfig(budget=a.budget, threshold=a.threshold, pool=a.pool,
                         audition=a.audition, keep=a.keep)
    result = run_arm(a.arm, vocab, target, cfg, a.seed, donors)
    result.update({
        "instance": spec, "test_index": a.test_index, "num_kets": num_kets(target),
        "target_sha256": hashlib.sha256(target.tobytes()).hexdigest()[:16],
        "library_path": a.library,
        "library_sha256": _sha(a.library) if a.library else None,
        "inspection": inspect(vocab, result["best_weights"], target, seed=a.seed),
        "host": platform.node(), "jax_backend": jax.default_backend(),
    })
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(result, f)
    hit = result["time_to_threshold"]
    print(f"{a.arm} {spec} seed={a.seed} F={result['best_fidelity']:.6f} "
          f"evals={result['evaluations']} hit={hit}", flush=True)
    return 0


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


if __name__ == "__main__":
    sys.exit(main())

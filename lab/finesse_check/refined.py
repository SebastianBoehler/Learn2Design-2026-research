"""Refined-reference losses (float64 iterative refinement on every differometor solve) for designs whose
Finesse value depends on matrix ordering (runs in .venv with differometor-fast on PYTHONPATH).

    PYTHONPATH=~/Documents/GitHub/differometor-fast/src .venv/bin/python -m lab.finesse_check.refined NAME...
"""

import json
import sys
from pathlib import Path

import jax

jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402

from lab.finesse_check.reference import make_problem, select_designs  # noqa: E402


def main():
    from differometor_fast.reference import differometor_eval_core, refined_eval_core

    out = Path("lab/finesse_check/out/refined.jsonl")
    designs = {d["name"]: d for d in select_designs()}
    for name in sys.argv[1:]:
        d = designs[name]
        prob = make_problem(d["seed"], d["band"])
        x = jnp.asarray(d["x"], dtype=jnp.float64)
        row = dict(name=name, plain=float(differometor_eval_core(prob)(x)[1].ravel()[0]))
        for steps in (3, 10):
            row[f"refined{steps}"] = float(refined_eval_core(prob, steps=steps)(x)[1].ravel()[0])
        print(json.dumps(row), flush=True)
        with open(out, "a") as fh:
            fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()

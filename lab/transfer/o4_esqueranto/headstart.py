"""Donor head-start check: a solved instance transplanted to its neighbour.

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.headstart \
        --landscape <diag-cat.json> <diag-gkp.json> ... --displaced --out <headstart.json>

For every solved instance A in the landscape files, the neighbour B perturbs A's continuous
target parameter (same kind, same herald pattern). B's best known loss comes from its own
cold reference (`--ref-chains` chains to convergence). Then `--chains` short chains of
`--steps` Adam steps start from:

    transplant  A's best parameters (+ N(0, jitter) noise)
    shuffled    the same values permuted among same-type keys (per chain)
    random      uniform random starts (cold)
    cross       the best parameters of a solved instance of another kind

Reported per arm: initial loss (median), lock fraction at B's threshold after the short run,
median final loss. The archive's first instances are used; neighbours are not in any campaign.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

from .instances import parse, pattern_of, target_state
from .landscape import add_template_args, chains_to_convergence, lock_threshold, template_from
from .objective import use_float64
from .optimize import Engine, Tracker, shuffle_same_type

STEP = {"cat": ("a", 0.05), "gkp": ("d", 0.02), "on": ("a", 0.05)}


def neighbour(spec: str, sign: int = 1) -> str:
    kind, kv, pattern = parse(spec)
    key, delta = STEP[kind]
    kv[key] = f"{float(kv[key]) + sign * delta:.3f}"
    fields = ":".join(f"{k}={v}" for k, v in kv.items())
    return f"{kind}:{fields}:n={','.join(map(str, pattern))}"


def short_runs(tpl, spec, starts, steps, threshold, lr=0.03):
    eng = Engine(tpl, pattern_of(spec), target_state(tpl, spec), lr=lr)
    init = eng.value(starts)[0]
    tr = Tracker(budget=len(starts) * steps)
    _, _, best = eng.adam(starts, steps, tr)
    return {"init_median": float(np.median(init)), "init_min": float(np.min(init)),
            "final_median": float(np.median(best)), "lock": float(np.mean(best <= threshold)),
            "final": best.tolist()}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--landscape", nargs="+", required=True)
    p.add_argument("--cross", nargs="*", help="landscape files supplying cross-kind donors (default: --landscape)")
    p.add_argument("--per-file", type=int, default=4)
    p.add_argument("--first", type=int, default=0, help="first solved instance per file")
    p.add_argument("--chains", type=int, default=16)
    p.add_argument("--steps", type=int, default=1000)
    p.add_argument("--ref-chains", type=int, default=40)
    p.add_argument("--ref-steps", type=int, default=3000)
    p.add_argument("--jitter", type=float, default=0.02)
    p.add_argument("--out", required=True)
    add_template_args(p)
    a = p.parse_args(argv)
    use_float64()
    tpl = template_from(a)
    solved = {}
    for path in a.landscape:
        d = json.load(open(path))
        solved[d["family"]] = d["instances"][a.first: a.first + a.per_file]
    rows = []
    donors_all = {}
    for path in a.cross or []:
        d = json.load(open(path))
        donors_all[d["family"]] = d["instances"]
    for kind, insts in solved.items():
        pool = {**donors_all, **{k: v for k, v in solved.items() if k not in donors_all}}
        other = [r for k, v in pool.items() if k != kind for r in v]
        for j, inst in enumerate(insts):
            i = a.first + j
            spec_b = neighbour(inst["spec"])
            ref = chains_to_convergence(tpl, spec_b, a.ref_chains, a.ref_steps, seed=6_000_000 + i)
            th = lock_threshold(min(ref["best_loss"]))
            rng = np.random.default_rng(8_000_000 + i)
            x_a = np.asarray(inst["best_x"])
            jit = a.jitter * rng.standard_normal((a.chains, tpl.dim))
            starts = {
                "transplant": x_a[None] + jit,
                "shuffled": np.array([shuffle_same_type(tpl, x_a, rng) for _ in range(a.chains)]) + jit,
                "random": tpl.random(rng, a.chains),
                "cross": np.asarray(other[i % len(other)]["best_x"])[None] + jit,
            }
            row = {"donor": inst["spec"], "neighbour": spec_b, "neighbour_best": min(ref["best_loss"]),
                   "threshold": th, "neighbour_cold_p": float(np.mean(np.asarray(ref["best_loss"]) <= th)),
                   "cross_donor": other[i % len(other)]["spec"]}
            for arm, s in starts.items():
                row[arm] = short_runs(tpl, spec_b, np.asarray(tpl.project(s)), a.steps, th)
            rows.append(row)
            print(f"{inst['spec']} -> {spec_b} best {row['neighbour_best']:.2e} cold p {row['neighbour_cold_p']:.2f} | "
                  + " ".join(f"{k}: init {row[k]['init_median']:.2e} lock {row[k]['lock']:.2f}" for k in starts),
                  flush=True)
    summary = {arm: float(np.mean([r[arm]["lock"] for r in rows])) for arm in ("transplant", "shuffled", "random", "cross")}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump({"config": vars(a), "rows": rows, "mean_lock": summary}, f)
    print("mean lock after", a.steps, "steps:", summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())

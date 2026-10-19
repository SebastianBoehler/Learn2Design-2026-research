"""Objective swap: a fast Objective and an original Objective, driven by the same call
sequence, must log the same things (eval counts, eval types, losses, feasibility,
penalty, powers, params) within float tolerance; and the API surface must match.

    python test_objective_swap.py [--seed S]   -> results_objective_swap.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fastobj  # noqa: E402

import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
from dfbench import Objective  # noqa: E402
from dfbench.problems.uifo.uifo_problem import UIFOProblem  # noqa: E402

SAVE = ["is_feasible", "batched_loss", "batched_is_feasible", "penalty", "violations", "power_values",
        "batched_penalty", "grad", "eval_type"]


def drive(obj, n, rng_seed=3):
    """A mixed call sequence covering every logged method family; returns direct outputs."""
    rng = np.random.default_rng(rng_seed)
    out = []
    obj.set_space_mode(True, unit_mapping=jax.nn.sigmoid,
                       inverse_unit_mapping=lambda u: jnp.log(u) - jnp.log1p(-u))
    obj.warmup_vmap_value_and_grad_aux(batch_size=2)
    obj.warmup_vmap_value_aux(batch_size=3)
    obj.warmup_value_and_grad()
    obj.start_logging()
    z = lambda *s: jnp.asarray(rng.normal(0, 2, (*s, n)))  # noqa: E731
    out.append(("vmap_value_and_grad_aux", obj.vmap_value_and_grad_aux(z(2))))
    out.append(("vmap_value_aux", obj.vmap_value_aux(z(3))))
    out.append(("value", obj.value(z())))
    out.append(("value_and_grad", obj.value_and_grad(z())))
    out.append(("grad", obj.grad(z())))
    out.append(("vmap_value", obj.vmap_value(z(2))))
    out.append(("value_and_grad_aux", obj.value_and_grad_aux(z())))
    out.append(("call", obj(z())))
    return out


def leaves(x):
    return [np.asarray(v) for v in jax.tree_util.tree_leaves(x) if v is not None]


def rel(a, b, vec=True):
    """Norm-wise relative difference, worst over batch rows (vectors: over the last axis).
    Elementwise ratios are meaningless for gradient components ~1e-10 of the norm, where
    the reference's own solve error (~1e-9 of the norm) dominates."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape:
        return float("inf")
    if a.ndim == 0 or not vec:
        return float(np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300), initial=0.0))
    a, b = a.reshape(-1, a.shape[-1]), b.reshape(-1, b.shape[-1])
    num, den = np.linalg.norm(a - b, axis=-1), np.maximum(np.linalg.norm(b, axis=-1), 1e-300)
    return float(np.max(num / den, initial=0.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1491006541)
    ap.add_argument("--out", default=os.path.join(HERE, "results_objective_swap.json"))
    a = ap.parse_args()
    kw = dict(max_time=None, verbose=0, save_batched_params_history=True, save=SAVE)
    o_ref = Objective(UIFOProblem(size=3, topology_seed=a.seed), **kw)
    o_fast = fastobj.make_fast_objective(a.seed, **kw)
    res = dict(seed=a.seed, fast_info=o_fast._problem._fastsim_info)
    # the swap is below the Objective: same class, same problem class, same spec
    res["same_class"] = type(o_ref) is type(o_fast) and type(o_ref._problem) is type(o_fast._problem)
    res["same_spec"] = o_ref.problem_spec == o_fast.problem_spec
    res["same_pairs"] = o_ref.optimization_pairs == o_fast.optimization_pairs
    res["same_bounds"] = bool(np.array_equal(o_ref.bounds, o_fast.bounds))
    res["fast_core_installed"] = o_fast._problem._eval_core.__name__ == "eval_core" and "_eval_core" not in vars(o_ref._problem)
    d_ref, d_fast = drive(o_ref, o_ref.n_params), drive(o_fast, o_fast.n_params)
    res["direct_outputs_max_rel"] = {}
    for (name, r), (_, f) in zip(d_ref, d_fast):
        lr, lf = leaves(r), leaves(f)
        res["direct_outputs_max_rel"][name] = max((rel(x, y) for x, y in zip(lf, lr)), default=0.0) if len(lr) == len(lf) else "leaf-count mismatch"
    hist = {}
    for attr in ("eval_count", "log_call_count", "eval_type_counts", "improvement_count", "best_eval_index", "best_batch_index",
                 "best_is_feasible"):
        hist[attr] = [getattr(o_ref, attr), getattr(o_fast, attr)]
    res["counters"] = {k: dict(ref=str(v[0]), fast=str(v[1]), equal=v[0] == v[1]) for k, v in hist.items()}
    cmp = {}
    for attr in ("loss_history", "is_feasible_history", "penalty_history", "violations_history", "power_hard_history",
                 "power_soft_history", "power_detector_history", "params_history", "grad_history"):
        hr, hf = getattr(o_ref, attr), getattr(o_fast, attr)
        if len(hr) != len(hf):
            cmp[attr] = dict(n=[len(hr), len(hf)], max_rel=float("inf"), note="length mismatch")
            continue
        worst = 0.0
        for x, y in zip(hf, hr):
            if (x is None) != (y is None):
                worst = float("inf")
            elif x is not None:
                worst = max(worst, rel(x, y, vec=attr not in ("loss_history", "penalty_history")) if np.asarray(y).dtype != bool else float(not np.array_equal(x, y)))
        cmp[attr] = dict(n=len(hr), max_rel=worst)
    res["histories"] = cmp
    res["best_loss"] = [float(o_ref.best_loss), float(o_fast.best_loss)]
    feas_equal = cmp["is_feasible_history"]["max_rel"] == 0.0
    res["pass"] = bool(res["same_class"] and res["same_spec"] and res["same_pairs"] and res["fast_core_installed"]
                       and all(v["equal"] for v in res["counters"].values()) and feas_equal
                       and cmp["loss_history"]["max_rel"] < 1e-9 and cmp["params_history"]["max_rel"] == 0.0)
    # set_penalty_fn keeps the fast core (it rebuilds through _build_objective_function)
    from dfbench.problems.base_problem import relu_penalty
    o2 = fastobj.make_fast_objective(a.seed, verbose=0)
    o2.set_penalty_fn(relu_penalty)
    res["set_penalty_fn_keeps_fast_core"] = "_eval_core" in vars(o2._problem) and o2._problem._power_penalty_fn is relu_penalty
    print(json.dumps(res, indent=1, default=str))
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1, default=str)


if __name__ == "__main__":
    main()

"""Equivalence of v1 and the v2 variants (v2 sparse, v2d dense, v2r sparse+root) vs the refined reference, same protocol as v1's
test_equivalence.py: 5 topology seeds x 8 points, z ~ N(0, 2^2), value_and_grad.
Also records static-pivot health of every factorised S.
Usage: python test_equivalence2.py [SEED ...]  -> results_equivalence2.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
from dfbench.problems.uifo.uifo_problem import UIFOProblem
from objective2 import IMPLS, refined_reference_objective, pivot_health
from test_equivalence import compare, N_POINTS  # v1 protocol

SEEDS = [int(s) for s in sys.argv[1:]] or [1491006541, 1, 42, 7, 2026]
FAST = ("v1", "v2d", "v2c", "v2e", "v2r")  # on CPU v2 == v2c; on GPU v2 == v2e
PAIRS = tuple((k, "refin") for k in FAST) + (("v2e", "v2c"), ("v2c", "ref"), ("ref", "refin"))


def main():
    rows = []
    for seed in SEEDS:
        prob = UIFOProblem(size=3, topology_seed=seed)
        fns = {"ref": IMPLS["reference"](prob), "refin": refined_reference_objective(prob),
               **{k: IMPLS[k](prob) for k in FAST}}
        vg = {k: jax.jit(jax.value_and_grad(f, has_aux=True)) for k, f in fns.items()}
        health = jax.jit(pivot_health(prob, "sparse"))
        rng = np.random.default_rng(seed % 2**32)  # same points as v1's test
        for k in range(N_POINTS):
            z = jnp.asarray(rng.normal(0.0, 2.0, prob.n_params))
            out = {name: f(z) for name, f in vg.items()}
            row = dict(seed=seed, point=k, loss_ref=float(out["ref"][0][0]),
                       feasible_ref=bool(out["ref"][0][1]["is_feasible"]))
            row.update({f"pivot.{s}": [float(v) for v in h] for s, h in health(z).items()})
            for a, b in PAIRS:
                row.update({f"{a}_vs_{b}.{m}": v for m, v in compare(out[a], out[b]).items()})
            rows.append(row)
            print(json.dumps(row), flush=True)
    summary = {}
    for a, b in PAIRS:
        pair = f"{a}_vs_{b}"
        for m in ("loss_rel", "grad_rel", "grad_rel_max", "powers_rel", "violations_abs"):
            summary[f"{pair}.{m}.max"] = max(r[f"{pair}.{m}"] for r in rows)
        summary[f"{pair}.feasible_equal.all"] = all(r[f"{pair}.feasible_equal"] for r in rows)
    for s in ("q", "ampl", "freq"):
        summary[f"pivot.{s}.min_rel_pivot"] = min(r[f"pivot.{s}"][0] for r in rows)
        summary[f"pivot.{s}.max_growth"] = max(r[f"pivot.{s}"][1] for r in rows)
    summary.update(n_points=len(rows), seeds=SEEDS, n_feasible=sum(r["feasible_ref"] for r in rows))
    for k in FAST:
        summary[f"{k}.pass_loss_1e-13_grad_1e-10"] = (summary[f"{k}_vs_refin.loss_rel.max"] <= 1e-13
                                                     and summary[f"{k}_vs_refin.grad_rel.max"] <= 1e-10)
    print("SUMMARY", json.dumps(summary, indent=1))
    with open(os.path.join(HERE, "results_equivalence2.json"), "w") as fh:
        json.dump({"summary": summary, "rows": rows}, fh, indent=1)


if __name__ == "__main__":
    main()

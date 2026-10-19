"""Equivalence of the fast vs reference dfbench UIFO objective.

z ~ N(0, 2^2) in dfbench's unbounded (sigmoid) space; loss, gradient and aux of
  ref    - dfbench's objective_function_aux (differometor.simulate, unmodified)
  refin  - the same reference with 3 float64 iterative-refinement steps per solve
  fast   - objective.fast_objective
Usage: python test_equivalence.py [SEED ...]   (default: 5 topology seeds)
"""
import json, os, sys
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
from dfbench.problems.uifo.uifo_problem import UIFOProblem
from objective import fast_objective, reference_objective, refined_reference_objective

SEEDS = [int(s) for s in sys.argv[1:]] or [1491006541, 1, 42, 7, 2026]
N_POINTS = 8
GROUPS = ("hard", "soft", "detector")


def compare(a, b):
    (la, aa), ga = a
    (lb, ab), gb = b
    pw_rel = max(float(np.max(np.abs(np.asarray(aa["power_values"][g]) - np.asarray(ab["power_values"][g]))
                           / np.maximum(np.abs(np.asarray(ab["power_values"][g])), 1e-300))) for g in GROUPS)
    return dict(
        loss_rel=float(abs(la - lb) / abs(lb)),
        grad_rel=float(jnp.linalg.norm(ga - gb) / jnp.linalg.norm(gb)),
        grad_rel_max=float(jnp.max(jnp.abs(ga - gb)) / jnp.max(jnp.abs(gb))),
        powers_identical=all(np.array_equal(aa["power_values"][g], ab["power_values"][g]) for g in GROUPS),
        powers_rel=pw_rel,
        feasible_equal=bool(aa["is_feasible"] == ab["is_feasible"]),
        violations_abs=float(jnp.max(jnp.abs(aa["violations"] - ab["violations"]))),
    )


def main():
    rows = []
    for seed in SEEDS:
        prob = UIFOProblem(size=3, topology_seed=seed)
        fast = fast_objective(prob)
        fns = {"ref": reference_objective(prob), "refin": refined_reference_objective(prob), "fast": fast}
        vg = {k: jax.jit(jax.value_and_grad(f, has_aux=True)) for k, f in fns.items()}
        rng = np.random.default_rng(seed % 2**32)
        for k in range(N_POINTS):
            z = jnp.asarray(rng.normal(0.0, 2.0, prob.n_params))
            out = {name: f(z) for name, f in vg.items()}
            row = dict(seed=seed, point=k, n_params=prob.n_params, share_core=bool(fast.share_core),
                       homodyne=bool(prob._homodyne), loss_ref=float(out["ref"][0][0]),
                       feasible_ref=bool(out["ref"][0][1]["is_feasible"]))
            for a, b in (("fast", "ref"), ("fast", "refin"), ("ref", "refin")):
                row.update({f"{a}_vs_{b}.{m}": v for m, v in compare(out[a], out[b]).items()})
            rows.append(row)
            print(json.dumps(row), flush=True)
    summary = {}
    for pair in ("fast_vs_ref", "fast_vs_refin", "ref_vs_refin"):
        for m in ("loss_rel", "grad_rel", "grad_rel_max", "powers_rel", "violations_abs"):
            summary[f"{pair}.{m}.max"] = max(r[f"{pair}.{m}"] for r in rows)
        summary[f"{pair}.powers_identical.all"] = all(r[f"{pair}.powers_identical"] for r in rows)
        summary[f"{pair}.feasible_equal.all"] = all(r[f"{pair}.feasible_equal"] for r in rows)
    summary.update(n_points=len(rows), seeds=SEEDS, n_feasible=sum(r["feasible_ref"] for r in rows),
                   n_share_core=sum(r["share_core"] for r in rows) // N_POINTS)
    print("SUMMARY", json.dumps(summary, indent=1))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_equivalence.json"), "w") as fh:
        json.dump({"summary": summary, "rows": rows}, fh, indent=1)


if __name__ == "__main__":
    main()

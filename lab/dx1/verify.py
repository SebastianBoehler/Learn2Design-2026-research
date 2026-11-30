"""DX1 verification and structure readout of a design on the REFERENCE simulator (plain dfbench UIFOProblem).

    .venv/bin/python lab/dx1/verify.py designs.jsonl [--top 3] [--out verified.jsonl]

Each row needs topology_seed and best_bounded (optimization_pairs order). The design goes through the official
Objective chart (x -> z = logit, clipped to |z| <= 36 -> x' = sigmoid_bounding(z)) so the checked x' is reachable
from the official Objective; loss and feasibility are the reference objective_function_aux at x'.
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path

import numpy as np

ZMAX = 36.0


def official_x(x, lb, ub):
    u = np.clip((np.asarray(x, np.float64) - lb) / (ub - lb), 1e-300, 1.0)
    z = np.clip(np.log(u) - np.log1p(-np.minimum(u, 1 - 1e-16)), -ZMAX, ZMAX)
    return lb + (ub - lb) / (1.0 + np.exp(-z))


def structure(prob, x, aux):
    """Power routing and bound use of one design."""
    keys = [f"{p[0]}|{p[-1]}" for p in prob.optimization_pairs]
    lb, ub = np.asarray(prob.bounds)
    hard = np.asarray(aux["power_values"]["hard"]).ravel()
    soft = np.asarray(aux["power_values"]["soft"]).ravel()
    det = np.asarray(aux["power_values"]["detector"]).ravel()
    at_lb = np.isclose(x, lb, rtol=0, atol=1e-6 * (ub - lb))
    at_ub = np.isclose(x, ub, rtol=0, atol=1e-6 * (ub - lb))
    prop = [k.split("|")[1] for k in keys]
    bound_use = {p: dict(n=int(c), at_lb=int(sum(at_lb[i] for i in range(len(x)) if prop[i] == p)),
                         at_ub=int(sum(at_ub[i] for i in range(len(x)) if prop[i] == p)))
                 for p, c in Counter(prop).items()}
    lasers = {keys[i].split("|")[0]: float(x[i]) for i in range(len(x)) if prop[i] == "power"}
    sq = {keys[i].split("|")[0]: float(x[i]) for i in range(len(x)) if prop[i] == "db"}
    return dict(hard_sorted_MW=[round(v / 1e6, 4) for v in sorted(hard, reverse=True)[:12]],
                n_hard_gt_1MW=int((hard > 1e6).sum()), n_hard_gt_3MW=int((hard > 3e6).sum()),
                hard_total_MW=float(hard.sum() / 1e6), soft_max_W=float(soft.max()), det_W=det.tolist(),
                lasers_W=lasers, squeeze_db=sq, bound_use=bound_use)


def check(row, top_structure=True):
    import differometor  # noqa: F401
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    prob = UIFOProblem(size=3, topology_seed=int(row["topology_seed"]))
    lb, ub = np.asarray(prob.bounds)
    x = official_x(row["best_bounded"], lb, ub)
    loss, aux = prob.objective_function_aux(x)
    out = dict(topology_seed=row["topology_seed"], claimed=row.get("best"), ref_loss=float(aux["sensitivity_loss"]),
               ref_objective=float(loss), ref_feasible=bool(aux["is_feasible"]), topology=prob.topology_string,
               max_dx=float(np.max(np.abs(x - np.asarray(row["best_bounded"])))))
    if top_structure:
        out["structure"] = structure(prob, x, aux)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("designs")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rows = [json.loads(l) for l in Path(a.designs).read_text().splitlines() if l.strip()]
    rows = sorted(rows, key=lambda r: r.get("best", 9))[:a.top]
    res = [dict(check(r), source=a.designs, row=r.get("row"), chart=r.get("chart"), power=r.get("power")) for r in rows]
    for r in res:
        print(json.dumps({k: r[k] for k in ("topology_seed", "claimed", "ref_loss", "ref_feasible", "max_dx")}))
    if a.out:
        with open(a.out, "a") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in res)


if __name__ == "__main__":
    sys.exit(main())

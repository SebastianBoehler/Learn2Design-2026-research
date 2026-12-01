"""DX1 grid-dependence check: does a design's depth depend on the official 50-point frequency grid?

    .venv/bin/python lab/dx1/dense.py designs.jsonl [more.jsonl ...] --out dense.jsonl [--n 500] [--top 1]

For each design (rows with topology_seed, best_bounded; best `--top` per topology per file) the REFERENCE
UIFOProblem is built with the official grid (50 log-spaced points, 20-5000 Hz) and with --n points over the same
range. Reported: loss on both grids (mean log10 of sensitivity over Voyager), feasibility (power does not depend on
the grid), and the dense per-point spread. A design that exploits the sampled points shows a dense loss well above
its 50-point loss and narrow dips that coincide with sampled frequencies.
"""
import argparse, json
from pathlib import Path

import numpy as np


def evaluate(seed, x, n):
    from dfbench.problems.uifo.uifo_problem import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=int(seed), n_frequencies=n)
    x = np.asarray(x, np.float64)
    _, aux = p.objective_function_aux(x)
    s = np.asarray(p.calculate_sensitivity(x)).ravel()
    ref = np.asarray(p._target_sensitivities).ravel()
    return float(aux["sensitivity_loss"]), bool(aux["is_feasible"]), np.log10(s / ref), np.asarray(p._frequencies).ravel()


def pick(path, top):
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    rows = [r for r in rows if r.get("best_bounded")]
    by = {}
    for r in sorted(rows, key=lambda r: r.get("best", 9)):
        by.setdefault(r["topology_seed"], []).append(r)
    return [r for v in by.values() for r in v[:top]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("designs", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--top", type=int, default=1)
    a = ap.parse_args()
    with open(a.out, "a") as fh:
        for path in a.designs:
            for r in pick(path, a.top):
                l50, f50, d50, _ = evaluate(r["topology_seed"], r["best_bounded"], 50)
                ln, fn, dn, fq = evaluate(r["topology_seed"], r["best_bounded"], a.n)
                rough = float(np.median(np.abs(np.diff(dn))))
                row = dict(source=path, case=r.get("case"), topology_seed=r["topology_seed"], claimed=r.get("best"),
                           loss50=l50, feasible=f50, n=a.n, loss_dense=ln, gap=ln - l50,
                           dense_min=float(dn.min()), dense_q10=float(np.percentile(dn, 10)),
                           dense_median=float(np.median(dn)), dense_q90=float(np.percentile(dn, 90)),
                           dense_max=float(dn.max()), dense_step_median=rough,
                           dense_step_max=float(np.max(np.abs(np.diff(dn)))))
                fh.write(json.dumps(row) + "\n")
                fh.flush()
                print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()
                                  if k in ("case", "topology_seed", "loss50", "loss_dense", "gap", "dense_step_max",
                                           "feasible")}), flush=True)


if __name__ == "__main__":
    main()

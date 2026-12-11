"""Are VALLEY's 4-h endpoints optimal? Exact KKT diagnosis and a second-order constrained polish.

For a saved design (a run's best, or a lane's best) this
  1. measures how far it is from a KKT point of  min sensitivity  s.t.  every port power <= limit,
     with exact gradients, the exact Jacobian of the near-active ports and the exact Lagrangian Hessian;
  2. optionally continues from it with a feasible second-order method (`--iterations`): each iteration
     rebuilds exact curvature, solves the saddle-free trust-region QP with linearised power limits
     (kkt.constrained_step) at several radii, and keeps the best trial that passes the hard power check.

Derivative cost is reported in gradient-query equivalents (one Hessian-vector product ~ 2, one Jacobian
row ~ 1), so the gain can be set against what a VALLEY finalist spends.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.polish --result RUN/result.json \
      --iterations 20 --out OUT.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from lab.valley_next.fable.exact import TOP, Oracle
from lab.valley_next.fable.kkt import constrained_step, kkt_report, multipliers

RADII = (1., .25, 1 / 16, 1 / 64)


def linearise(oracle, y, width):
    """Everything the step needs at y: values, exact derivatives and multiplier estimates."""
    s, ratio, feasible = oracle.values(y)
    s, ratio, feasible = float(s[0]), ratio[0], bool(feasible[0])
    index = oracle.top_ports(ratio)
    log_ratio = np.log(ratio[index])
    gradient = oracle.gradient(y)
    jacobian = oracle.jacobian(y, index)
    near = log_ratio >= -width
    lam = np.zeros(TOP)
    lam[near], _ = multipliers(gradient, jacobian[near])
    hessian = oracle.hessian(y, index, lam)
    return dict(s=s, ratio=ratio, feasible=feasible, index=index, log_ratio=log_ratio, gradient=gradient,
                jacobian=jacobian, near=near, lam=lam, hessian=hessian)


def diagnose(state, active_width=1e-6):
    """KKT report with ports within active_width (log power) of the limit treated as active."""
    active = state["log_ratio"] >= -active_width
    lam, _ = multipliers(state["gradient"], state["jacobian"][active])
    report = kkt_report(state["gradient"], state["hessian"], state["jacobian"][active], lam)
    report.update(sensitivity=state["s"], feasible=state["feasible"], active_ports=int(active.sum()),
                  top_power_ratios_minus_1=[float(v - 1) for v in state["ratio"][state["index"]][:4]],
                  near_ports=int(state["near"].sum()))
    return report


def polish(oracle, y, iterations, radius=.1, width=.05, margin=1e-9, log=print):
    """Feasible second-order descent from y. Returns the trace and the final point."""
    state = linearise(oracle, y, width)
    # A saved best can sit 1e-11 over a limit on another machine: then any feasible trial is progress.
    incumbent = lambda st: st["s"] if st["feasible"] else np.inf
    trace = [dict(iteration=0, sensitivity=state["s"], radius=radius, **{k: diagnose(state)[k] for k in
                  ("kkt_residual_relative", "reduced_gradient_norm", "active_ports", "reduced_negative")})]
    for it in range(1, iterations + 1):
        near = state["near"]
        trials = []
        for factor in RADII:
            step, nu, mu, decrease = constrained_step(state["hessian"], state["gradient"], state["jacobian"][near],
                                                      state["log_ratio"][near], radius * factor, margin)
            trials.append(dict(step=step, radius=radius * factor, predicted=decrease, length=float(np.linalg.norm(step))))
        points = np.stack([y + t["step"] for t in trials])
        s, ratio, feasible = oracle.values(points)
        # One second-order correction for trials that the constraint curvature pushed over a limit:
        # the minimum-norm move that restores the linearised working set at the trial's own values.
        fix = [i for i in range(len(trials)) if not feasible[i] and np.isfinite(s[i])]
        if fix and near.any():
            J = state["jacobian"][near]
            for i in fix:
                excess = np.log(ratio[i][state["index"]][near]) + margin
                correction = -J.T @ np.linalg.lstsq(J @ J.T, np.maximum(excess, 0.), rcond=None)[0]
                points[i] = points[i] + correction
            s2, ratio2, feasible2 = oracle.values(points[fix])
            for j, i in enumerate(fix):
                s[i], feasible[i] = s2[j], feasible2[j]
        ok = feasible & np.isfinite(s) & (s < incumbent(state))
        row = dict(iteration=it, radius=radius, trial_sensitivity=[float(v) for v in s],
                   trial_feasible=[bool(v) for v in feasible], predicted=[t["predicted"] for t in trials],
                   corrected=fix)
        if ok.any():
            best = int(np.argmin(np.where(ok, s, np.inf)))
            gain = min(incumbent(state), trace[0]["sensitivity"]) - float(s[best])
            y = points[best]
            radius = min(100., trials[best]["radius"] * (4. if best == 0 else 1.))
            state = linearise(oracle, y, width)
            row.update(accepted=best, gain=gain)
        else:
            radius *= RADII[-1] / 2
            row.update(accepted=None, gain=0.)
        report = diagnose(state)
        row.update(sensitivity=state["s"], kkt_residual_relative=report["kkt_residual_relative"],
                   reduced_gradient_norm=report["reduced_gradient_norm"], active_ports=report["active_ports"])
        trace.append(row)
        log(f"  it {it:3d} s {state['s']:+.6f} gain {row['gain']:.2e} radius {row['radius']:.1e} "
            f"accepted {row['accepted']} active {report['active_ports']} kkt {report['kkt_residual_relative']:.1e}")
        if radius < 1e-13:
            break
    return trace, y, state


def load_design(result, lane):
    if lane is None:
        return np.asarray(result["best_bounded"]), result["best"]
    entry = next(e for e in result["lanes"] if e["lane"] == lane)
    return np.asarray(entry["best_bounded"]), entry["best_loss"]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--result", type=Path, required=True, help="a lab/valley result.json")
    p.add_argument("--lane", type=int, help="polish this lane's best design instead of the run's best")
    p.add_argument("--iterations", type=int, default=0, help="0: diagnosis only")
    p.add_argument("--radius", type=float, default=.1)
    p.add_argument("--width", type=float, default=.05, help="log-power distance below a limit to linearise a port")
    p.add_argument("--core", choices=("difo", "reference"), default="difo")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    result = json.loads(a.result.read_text())
    bounded, saved = load_design(result, a.lane)
    started = perf_counter()
    oracle = Oracle(result["topology_seed"], a.core, float(result["config"]["beamsplitter_gamma"]))
    y = oracle.to_chart(bounded)
    state = linearise(oracle, y, a.width)
    report = diagnose(state)
    out = dict(run=f"{a.result.parent.parent.name}/{a.result.parent.name}", lane=a.lane, topology=result["topology"],
               saved_loss=saved, dimension=oracle.dimension, core=a.core, start=report,
               round_trip_shift=float(state["s"] - saved))
    print(out["run"], "saved", round(saved, 6), "chart round trip", round(state["s"], 6), "feasible", state["feasible"],
          "active", report["active_ports"], "kkt", f"{report['kkt_residual_relative']:.2e}",
          "reduced grad", f"{report['reduced_gradient_norm']:.2e}", "neg", report["reduced_negative"], flush=True)
    if a.iterations:
        trace, y, state = polish(oracle, y, a.iterations, a.radius, a.width, log=lambda m: print(m, flush=True))
        calls = oracle.calls
        out.update(trace=trace, end=diagnose(state), final_sensitivity=state["s"], gain=float(out["start"]["sensitivity"] - state["s"]),
                   final_bounded=oracle.to_bounded(y).tolist(), calls=calls,
                   gradient_query_equivalents=calls["values"] + calls["gradients"] + calls["jacobian_rows"] + 2 * calls["hvps"])
    out["seconds"] = perf_counter() - started
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))
    print("gain", out.get("gain"), "seconds", round(out["seconds"]), flush=True)


if __name__ == "__main__":
    main()

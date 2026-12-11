"""Kicked restarts from a converged finalist: does a neighbouring basin lie deeper?

Starts unchanged lab.valley lanes (fresh curvature prior, radius 0.1) at y* + sigma * u, where y* is a
saved design in chart coordinates and u a random unit vector, one lane per sigma. sigma = 0 restarts
the lane in place and tests whether the original lane had stalled rather than converged.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.restart --result RUN/result.json \
      --sigmas 0 0.1 0.3 1 --queries 4000 --out OUT.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from lab.valley.evaluator import Evaluator, make_objective
from lab.valley.lanes import Lane, Sample
from lab.valley.step import ValleyStep

MARKS = (100, 250, 500, 1000, 2000, 4000, 8000, 16000)


def soft_basis(hessian, jacobian, cutoff):
    """Orthonormal directions that keep the active ports at their limits to first order and along
    which the Lagrangian curvature is at most `cutoff` in magnitude: the valley floors."""
    if len(jacobian):
        _, sv, vt = np.linalg.svd(jacobian, full_matrices=True)
        Z = vt[int(np.sum(sv > 1e-10 * sv[0])):].T
    else:
        Z = np.eye(len(hessian))
    values, vectors = np.linalg.eigh(Z.T @ hessian @ Z)
    return Z @ vectors[:, np.abs(values) <= cutoff]


def kicked_starts(y, sigmas, seed, basis=None):
    """One start per sigma: y + sigma * random unit vector, drawn inside span(basis) if given."""
    rng = np.random.default_rng(seed)
    starts = []
    for sigma in sigmas:
        u = rng.normal(size=len(y)) if basis is None else basis @ rng.normal(size=basis.shape[1])
        starts.append(y + sigma * u / np.linalg.norm(u))
    return np.stack(starts)


def run_lanes(evaluator, starts, queries, scatter, seed, log=None):
    """Advance one lab.valley lane per start in lock-step; returns per-lane traces of best feasible loss."""
    seeds = np.random.SeedSequence(seed).spawn(len(starts))
    lanes = [Lane(i, y.copy(), ValleyStep(len(y)), np.random.default_rng(s), scatter)
             for i, (y, s) in enumerate(zip(starts, seeds))]
    curves = [[] for _ in lanes]
    row = 0
    while min(lane.queries for lane in lanes) < queries:
        proposals = [lane.propose() for lane in lanes]
        batch = evaluator.evaluate(np.stack([q.y for q in proposals]))
        for i, (lane, query) in enumerate(zip(lanes, proposals)):
            row += 1
            sample = Sample(batch.bounded[i], float(batch.losses[i]), batch.gradients[i],
                            float(batch.sensitivity[i]), float(batch.penalties[i]), bool(batch.feasible[i]))
            lane.consume(query, sample, row)
            if lane.queries in MARKS or lane.queries == queries:
                curves[i].append([lane.queries, lane.best_loss if np.isfinite(lane.best_loss) else None])
        if log and lanes[0].queries % 500 == 0:
            log(f"  {lanes[0].queries:6d} " + " ".join(f"{lane.best_loss:+.4f}" for lane in lanes))
    return lanes, curves


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--result", type=Path, required=True)
    p.add_argument("--lane", type=int, help="restart from this lane's best design instead of the run's best")
    p.add_argument("--sigmas", type=float, nargs="+", default=[0., .1, .3, 1.])
    p.add_argument("--queries", type=int, default=4000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--scatter", type=float, default=0., help="roughness rule threshold; 0 switches it off")
    p.add_argument("--soft", type=float, help="kick only along active-limit tangents with |curvature| <= this")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    if len(a.sigmas) > 4:
        p.error("at most four lanes per process on the Mac CPU")
    result = json.loads(a.result.read_text())
    entry = result if a.lane is None else next(e for e in result["lanes"] if e["lane"] == a.lane)
    saved = result["best"] if a.lane is None else entry["best_loss"]
    obj, core = make_objective(result["topology_seed"], "difo", 50, None, None, 1.)
    evaluator = Evaluator(obj, float(result["config"]["beamsplitter_gamma"]))
    y = evaluator.chart.inverse(np.asarray(entry["best_bounded"]))
    basis = None
    if a.soft is not None:
        from lab.valley_next.fable.exact import Oracle
        from lab.valley_next.fable.polish import linearise

        state = linearise(Oracle(result["topology_seed"], "difo", float(result["config"]["beamsplitter_gamma"])), y, .05)
        basis = soft_basis(state["hessian"], state["jacobian"][state["log_ratio"] >= -1e-3], a.soft)
        print("soft directions", basis.shape[1], "of", len(y), flush=True)
    obj.start_logging()
    started = perf_counter()
    lanes, curves = run_lanes(evaluator, kicked_starts(y, a.sigmas, a.seed, basis), a.queries, a.scatter, a.seed,
                              log=lambda m: print(m, flush=True))
    out = dict(run=f"{a.result.parent.parent.name}/{a.result.parent.name}", lane=a.lane, topology=result["topology"],
               saved_loss=saved, queries=a.queries, seed=a.seed, scatter=a.scatter, core=core.get("difo_version"),
               soft_cutoff=a.soft, soft_directions=None if basis is None else int(basis.shape[1]),
               seconds=perf_counter() - started,
               lanes=[dict(sigma=s, best=lane.best_loss if np.isfinite(lane.best_loss) else None,
                           gain_over_saved=(saved - lane.best_loss) if np.isfinite(lane.best_loss) else None,
                           distance_from_start=float(np.linalg.norm(lane.y - y)), radius=lane.radius,
                           rejected=lane.rejections, curve=curve,
                           best_bounded=lane.best.x.tolist() if lane.best is not None else None)
                      for s, lane, curve in zip(a.sigmas, lanes, curves)])
    for row, lane_trace in zip(out["lanes"], lanes):
        row["queries_run"] = lane_trace.queries
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))
    for row in out["lanes"]:
        print("sigma", row["sigma"], "best", row["best"], "gain", row["gain_over_saved"], "moved", round(row["distance_from_start"], 3))


if __name__ == "__main__":
    main()

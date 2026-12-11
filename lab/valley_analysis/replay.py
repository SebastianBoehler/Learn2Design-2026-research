"""Instrumented CPU replay of VALLEY and Adam lanes from the pilot's transferred starts.

The query logs record losses, acceptance and radius but not the curvature model. This replay runs
selected lanes of a pilot topology with the unchanged lab.valley step and lane code on CPU difo and
records, per trial: eigenvalue signs and range of the SR1 model, the share of the step and of the
predicted decrease carried by negative-curvature eigendirections, trust-region activity, the
damping factor and the step length. At the end it builds a finite-difference Hessian (in chart
coordinates y) at each lane's incumbent and reports its spectrum and the width of the valley.

CPU numerics differ from the H100 runs, so lanes diverge from the logged ones after some
hundred queries; the replay characterises the mechanism, not the exact pilot trajectories.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_analysis.replay --step valley \
      --lanes 0 5 17 30 --queries 800 --out OUT.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from lab.valley.evaluator import Evaluator, make_objective
from lab.valley.lanes import Lane, Sample
from lab.valley.starts import FUSED, make_starts, pair_key
from lab.valley.step import CURVATURE_FLOOR, KAPPA, PRIOR, AdamStep, ValleyStep


def curvature_record(lane, proposal):
    lam, vectors = lane.step.eigenvalues, lane.step.vectors
    g = vectors.T @ lane.current.gradient
    c = vectors.T @ proposal.step
    neg = lam < -10 * PRIOR
    absl = np.maximum(np.abs(lam), CURVATURE_FLOOR)
    delta2 = float(np.sum(g * g / absl))
    decrease = -g * c  # per-direction first-order decrease
    total = max(float(np.sum(decrease)), 1e-300)
    return dict(neg_count=int(neg.sum()), lam_min=float(lam.min()), lam_max=float(lam.max()),
                neg_step_share=float(np.sum(c[neg] ** 2) / max(np.sum(c ** 2), 1e-300)),
                neg_decrease_share=float(np.sum(decrease[neg]) / total),
                shift=float(proposal.shift), damping=1. / (1. + delta2 / KAPPA),
                step=float(np.linalg.norm(proposal.step)))


def hessian(evaluator, y, h, chunk=4):
    d = len(y)
    points = [y + s * h * e for e in np.eye(d) for s in (1., -1.)]
    grads = []
    for i in range(0, len(points), chunk):
        grads.extend(evaluator.evaluate(np.stack(points[i:i + chunk])).gradients)
    grads = np.asarray(grads).reshape(d, 2, d)
    H = (grads[:, 0] - grads[:, 1]) / (2 * h)
    return .5 * (H + H.T)


def spectrum(H, gradient):
    lam, vec = np.linalg.eigh(H)
    order = np.argsort(-np.abs(lam))
    lam, vec = lam[order], vec[:, order]
    top = vec[:, 0]
    # Coordinates carrying the stiffest direction (chart names resolved by the caller).
    return dict(abs_max=float(abs(lam[0])), abs_median=float(np.median(np.abs(lam))),
                negative=int(np.sum(lam < -1e-6 * abs(lam[0]))), negative_mass=float(np.sum(np.abs(lam[lam < 0])) / np.sum(np.abs(lam))),
                width_for_0p01=float(np.sqrt(2 * .01 / abs(lam[0]))),
                top10=[float(v) for v in lam[:10]], top_direction_coords=[int(i) for i in np.argsort(-np.abs(top))[:5]],
                top_direction_weight=[float(top[i] ** 2) for i in np.argsort(-np.abs(top))[:5]],
                gradient_norm=float(np.linalg.norm(gradient)))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--topology-seed", type=int, default=98591154)  # r3-c1
    p.add_argument("--step", choices=("valley", "adam"), default="valley")
    p.add_argument("--lanes", type=int, nargs="+", required=True)
    p.add_argument("--queries", type=int, default=800)
    p.add_argument("--adam-lr", type=float, default=.01)
    p.add_argument("--scatter", type=float, default=3e-8)
    p.add_argument("--hessian-h", type=float, nargs="*", default=[1e-6, 1e-8])
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)

    obj, core = make_objective(a.topology_seed, "difo", 50, None, None, 1.)
    ev = Evaluator(obj, np.sqrt(2.))
    starts, lineage, _ = make_starts(FUSED / "data/assets/lib-v6.json", obj._problem.topology_string,
                                     obj.optimization_pairs, obj.bounds, 48, True)
    y0 = ev.chart.inverse(starts)
    seeds = np.random.SeedSequence(1).spawn(48)
    lanes = []
    for i in a.lanes:
        step = ValleyStep(y0.shape[1]) if a.step == "valley" else AdamStep(y0.shape[1], a.adam_lr, 1.)
        lanes.append(Lane(i, y0[i].copy(), step, np.random.default_rng(seeds[i]), a.scatter))
    obj.start_logging()
    traces = {lane.number: [] for lane in lanes}
    started = perf_counter()
    row = 0
    while min(lane.queries for lane in lanes) < a.queries:
        queries = [lane.propose() for lane in lanes]
        notes = [curvature_record(lane, q.proposal) if a.step == "valley" and q.kind == "trial" else
                 (dict(step=float(np.linalg.norm(q.y - lane.y))) if q.kind == "trial" else {})
                 for lane, q in zip(lanes, queries)]
        batch = ev.evaluate(np.stack([q.y for q in queries]))
        for i, (lane, q, note) in enumerate(zip(lanes, queries, notes)):
            row += 1
            s = Sample(batch.bounded[i], float(batch.losses[i]), batch.gradients[i], float(batch.sensitivity[i]),
                       float(batch.penalties[i]), bool(batch.feasible[i]))
            accepted, rho = lane.consume(q, s, row)
            traces[lane.number].append(dict(n=lane.queries, kind=q.kind, loss=s.loss, sens=s.sensitivity,
                                            pen=s.penalty, feas=s.feasible, acc=accepted, rho=rho,
                                            radius=lane.radius, **note))
    run_seconds = perf_counter() - started
    out = dict(topology_seed=a.topology_seed, step=a.step, lanes=a.lanes, queries=a.queries, core=core["difo_version"],
               run_seconds=run_seconds, keys=list(map(pair_key, obj.optimization_pairs)),
               donors=[lineage[i] for i in a.lanes], traces=traces, endpoints={})
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, default=float))  # traces first; the Hessians take longer
    endpoints = out["endpoints"]
    for lane in lanes:
        end = dict(best=lane.best_loss, current_loss=lane.current.loss, current_penalty=lane.current.penalty,
                   current_feasible=lane.current.feasible)
        for h in a.hessian_h:
            end[f"hessian_h{h:g}"] = spectrum(hessian(ev, lane.y, h), lane.current.gradient)
        if a.step == "valley":
            lam = lane.step.eigenvalues
            end["sr1_model"] = dict(abs_max=float(np.abs(lam).max()), negative=int(np.sum(lam < -10 * PRIOR)),
                                    top10=[float(v) for v in lam[np.argsort(-np.abs(lam))[:10]]])
        endpoints[lane.number] = end
        a.out.write_text(json.dumps(out, default=float))
    for k, e in endpoints.items():
        h = e[f"hessian_h{a.hessian_h[0]:g}"]
        print(k, round(e["best"], 3), "Hmax %.3g width %.2g neg %d" % (h["abs_max"], h["width_for_0p01"], h["negative"]))


if __name__ == "__main__":
    main()

"""Donor-free start priors: uniform in the parameter box against uniform in the optimiser's chart.

`--starts uniform` in lab.valley draws each parameter uniformly inside its box. The chart maps a
uniform coordinate to an arcsine-distributed parameter (reflectivities pile up near 0 and 1, lengths
and masses are log-uniform between their bounds), so drawing starts uniformly in chart coordinates is
a different donor-free prior that needs no design data: mostly open paths and near-perfect mirrors.
This runs unchanged lab.valley lanes from either prior and reports best feasible loss at fixed queries.

  JAX_PLATFORMS=cpu .venv/bin/python -m lab.valley_next.fable.startprior --topology-seed SEED \
      --prior chart --lanes 4 --queries 1500 --seed 0 --out OUT.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from lab.valley.chart import SCALE
from lab.valley.evaluator import Evaluator, make_objective
from lab.valley_next.fable.restart import run_lanes


def box_uniform(chart, count, seed):
    """The runner's `--starts uniform`: uniform inside the stock box, mapped to chart coordinates."""
    rng = np.random.default_rng([int(seed), 0x5EED])
    designs = chart.low + chart.width * rng.uniform(.001, .999, size=(count, chart.low.size))
    return chart.inverse(designs)


def chart_uniform(chart, count, seed):
    """Uniform in chart coordinates: scalars on [0, S]; each (reflectivity, tuning) and squeezer pair
    uniform in radius on [0, S] and in angle, so the radial law matches the scalar coordinates."""
    rng = np.random.default_rng([int(seed), 0xC4A7])
    y = rng.uniform(0., SCALE, size=(count, chart.low.size))
    for i, j, _ in (chart.optics, chart.squeezers):
        radius = rng.uniform(0., SCALE, size=(count, len(i)))
        angle = rng.uniform(-np.pi, np.pi, size=(count, len(i)))
        y[:, i], y[:, j] = radius * np.cos(angle), radius * np.sin(angle)
    return y


PRIORS = dict(box=box_uniform, chart=chart_uniform)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--topology-seed", type=int, required=True)
    p.add_argument("--prior", choices=sorted(PRIORS), required=True)
    p.add_argument("--lanes", type=int, default=4)
    p.add_argument("--queries", type=int, default=1500)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    if a.lanes > 4:
        p.error("at most four lanes per process on the Mac CPU")
    obj, core = make_objective(a.topology_seed, "difo", 50, None, None, 1.)
    evaluator = Evaluator(obj, np.sqrt(2.))
    starts = PRIORS[a.prior](evaluator.chart, a.lanes, a.seed)
    obj.start_logging()
    started = perf_counter()
    lanes, curves = run_lanes(evaluator, starts, a.queries, 0., a.seed, log=lambda m: print(m, flush=True))
    out = dict(topology_seed=a.topology_seed, prior=a.prior, seed=a.seed, queries=a.queries,
               core=core.get("difo_version"), seconds=perf_counter() - started,
               lanes=[dict(best=lane.best_loss if np.isfinite(lane.best_loss) else None, first_feasible_query=lane.best_query,
                           curve=curve, rejected=lane.rejections, radius=lane.radius) for lane, curve in zip(lanes, curves)])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1))
    print(a.prior, [row["best"] for row in out["lanes"]])


if __name__ == "__main__":
    main()

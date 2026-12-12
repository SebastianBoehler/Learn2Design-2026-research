"""K1 boundary-first starts at any lane count, for four-hour runs (e.g. with ``--allocation recycle``).

``make_cells`` ties each start to one of the 96 first-cut rejects. Its ``recombine`` step permutes every column
independently, so the learned side law it uses is per coordinate: the share of (cooled) rejects above the middle
of the range. This module draws ``--lanes`` rows from that same law, with the same concentration rule (a
coordinate sits ``INSET`` from its chosen bound with probability 0.8 for ``high``, else at the truncated interior
draw), the same log scaling for masses and lengths, and a uniform chart angle per polar pair. No evaluator, donor
library or other run is read; the rejects come from a finished ``--starts uniform`` halving run of the same
topology, whose queries are outside the new run's budget (report them).

    .venv/bin/python -m lab.valley_next.k1.scale_cells RUN_DIR --cell high-learned --lanes 768 [--out DIR]

writes DIR/k1-<cell>-n<lanes>/t<topology_seed>.json (``--starts file --start-file k1-<cell>-n<lanes>``).
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from lab.valley.starts import file_starts
from lab.valley_next.gpt.launch import EDGE, INSET
from lab.valley_next.gpt.transport import recombine
from lab.valley_next.k1.make_cells import place, shared_angles, start_file, upper_share
from lab.valley_next.k1.space import OUT, Space, load_cut, write_once

CONCENTRATION = dict(high=.8, zero=0.)
SIDES = ("learned", "coin")


def side_law(points, lo, hi, logs, seed):
    """Per-coordinate probability of the upper side, as make_cells' learned cells see it (cooled rejects)."""
    rng = np.random.default_rng([int(seed), 0xFACE])
    cooled = lo + recombine((points - lo) / (hi - lo), rng) * (hi - lo)
    u = (cooled - lo) / (hi - lo)
    u[:, logs] = np.log(cooled[:, logs] / lo[logs]) / np.log(hi[logs] / lo[logs])
    return (u > .5).mean(axis=0)


def scaled(result, cut, lanes, concentration, side, seed):
    """(space, designs) with ``lanes`` rows."""
    space = Space(result["optimization_keys"], result["config"]["beamsplitter_gamma"])
    if len(space.free):
        raise ValueError(f"{len(space.free)} angular coordinates have no polar partner; decide this case by hand")
    points = np.array([lane["final_bounded"] for lane in cut], dtype=np.float64)
    scalar = ~space.angular
    lo, hi, logs = space.lo[scalar], space.hi[scalar], space.logs[scalar]
    p_upper = side_law(points[:, scalar], lo, hi, logs, seed)
    rng = np.random.default_rng([int(seed), 0x5CA1E, lanes])
    shape = (lanes, int(scalar.sum()))
    assign = rng.random(shape)
    interior = np.sin(rng.uniform(np.arcsin(np.sqrt(EDGE)), np.pi / 4, shape))**2
    slack = np.where(assign < CONCENTRATION[concentration], INSET, interior)
    draw = rng.random(shape)
    upper = draw < (p_upper if side == "learned" else .5)
    x = np.empty((lanes, len(space.keys)))
    x[:, scalar] = place(slack, upper, lo, hi, logs)
    x[:, space.angular] = shared_angles(space, lanes, np.random.default_rng([int(seed), 0xA61E, lanes]))
    if not ((x > space.lo) & (x < space.hi)).all() or len(np.unique(x, axis=0)) != lanes:
        raise RuntimeError("generated starts leave the open box or repeat")
    return space, x, p_upper


def make(run, cell, lanes, out, seed=None, force=False):
    concentration, side = cell.split("-")
    if concentration not in CONCENTRATION or side not in SIDES:
        raise ValueError(f"unknown cell {cell!r}; use one of {[f'{c}-{s}' for c in CONCENTRATION for s in SIDES]}")
    result, cut, source = load_cut(run)
    seed = source["optimizer_seed"] if seed is None else int(seed)
    space, x, p_upper = scaled(result, cut, int(lanes), concentration, side, seed)
    here = Path(__file__)
    name = f"k1-{cell}-n{lanes}"
    provenance = dict(kind="k1-scaled-cell", cell=cell, concentration=concentration, side=side, lanes=int(lanes),
                      seed=seed, edge=EDGE, inset=INSET, source=source, generator="lab.valley_next.k1.scale_cells",
                      generator_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in (here, here.with_name("make_cells.py"), here.with_name("space.py"))},
                      upper_law_sha256=hashlib.sha256(p_upper.tobytes()).hexdigest(),
                      outside_budget_queries=source["lanes"] * source["cut_queries"])
    path = Path(out) / name / f"t{source['topology_seed']}.json"
    sha = write_once(path, start_file(result, x, provenance), force)
    file_starts(path, source["topology_seed"], (space.lo, space.hi), int(lanes), space.keys)
    return dict(file=str(path), sha256=sha, start_file=name, topology=source["topology"], lanes=int(lanes),
                occupancy=space.occupancy(x)["all"], upper_share=upper_share(space, x))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("run", type=Path, help="directory of a finished --starts uniform halving run (result.json)")
    p.add_argument("--cell", default="high-learned", help="<high|zero>-<learned|coin>")
    p.add_argument("--lanes", type=int, required=True)
    p.add_argument("--out", type=Path, default=OUT / "starts")
    p.add_argument("--seed", type=int, help="generator seed (default: the run's optimizer seed)")
    p.add_argument("--force", action="store_true")
    a = p.parse_args(argv)
    print(json.dumps(make(a.run, a.cell, a.lanes, a.out, a.seed, a.force)))


if __name__ == "__main__":
    main()

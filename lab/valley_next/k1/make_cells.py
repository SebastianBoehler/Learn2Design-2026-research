"""K1 start files: six cells of fresh starts built from one uniform run's first-cut rejects.

Four cells cross face concentration (each site's occupancy after cooling the rejects, or 0.8) with the side
of the face (learned from the rejects, or a fair coin); they are bit for bit the output of
``lab.valley_next.gpt.launch.matched``. Two more isolate what a difference means: ``k1-zero-coin`` has the same
off-face law, log scaling and coin sides with no coordinate on a face, and ``k1-high-fixed`` has the distances
of the 0.8 cells with sides drawn from a per-property table frozen on the development cases. Each mirror
(reflectivity, tuning) and squeezer (db, angle) pair gets one uniform chart angle per lane, drawn once and
used in every cell. No evaluator, donor library or other run is read.

    .venv/bin/python -m lab.valley_next.k1.make_cells RUN_DIR [--out DIR] [--seed N] [--force]

writes DIR/<cell>/t<topology_seed>.json (the runner's ``--start-file`` set layout) and
DIR/k1-manifest-t<topology_seed>.json. The designs are a function of result.json and the seed only; each
file also records the hashes of the generating sources.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from lab.valley.starts import START_SCHEMA, file_starts, uniform_starts
from lab.valley_next.gpt.launch import EDGE, INSET, matched
from lab.valley_next.gpt.transport import recombine
from lab.valley_next.k1.space import OUT, Space, load_cut, write_once

CELLS = {"k1-zero-coin": ("zero", "coin"), "k1-observed-learned": ("observed", "learned"),
         "k1-observed-coin": ("observed", "coin"), "k1-high-learned": ("high", "learned"),
         "k1-high-coin": ("high", "coin"), "k1-high-fixed": ("high", "fixed")}
# Share of upper sides per property in the learned cells of b173 r4-c1 and r4-c2 (development cases; 0.9308,
# 0.7296, 0.2312, 0.5589 and 0.48/0.52 measured Dec 12), rounded and frozen before any held-out case is read.
FIXED_UPPER = dict(mass=.93, reflectivity=.73, power=.23, length=.56, db=.50)
FLAGS = ("--step valley --core difo --starts file --start-file {name} --lanes {lanes} --rungs 500:1000 "
         "--finalist-queries 2000")
MANIFEST_SCHEMA = "learn2design.k1.manifest.v2"


def draws(cut, lo, hi, logs, props, seed):
    """Distances to the chosen side per concentration and sides per rule, on the nonangular columns.

    The first stream replays ``launch.matched`` draw for draw, keeping the pieces it does not return;
    ``build`` checks the replay against that function. The fixed sides use a stream of their own."""
    rng = np.random.default_rng([int(seed), 0xFACE])
    cooled = lo + recombine((cut - lo) / (hi - lo), rng) * (hi - lo)
    u = (cooled - lo) / (hi - lo)
    u[:, logs] = np.log(cooled[:, logs] / lo[logs]) / np.log(hi[logs] / lo[logs])
    rate = (np.minimum(u, 1 - u) < EDGE).mean(axis=0)
    assign = rng.random(u.shape)
    interior = np.sin(rng.uniform(np.arcsin(np.sqrt(EDGE)), np.pi / 4, u.shape))**2
    coin = rng.random(u.shape) < .5
    share = np.array([FIXED_UPPER[prop] for prop in props])
    fixed = np.random.default_rng([int(seed), 0xF1ED]).random(u.shape) < share
    slack = dict(zero=interior, observed=np.where(assign < rate, INSET, interior),
                 high=np.where(assign < .8, INSET, interior))
    return slack, dict(learned=u > .5, coin=coin, fixed=fixed)


def place(slack, upper, lo, hi, logs):
    """Physical values at ``slack`` from the chosen bound, in log units for masses and lengths."""
    fraction = np.where(upper, 1 - slack, slack)
    x = lo + (hi - lo) * fraction
    x[:, logs] = lo[logs] * (hi[logs] / lo[logs])**fraction[:, logs]
    return x


def shared_angles(space, count, rng):
    """Physical values of the angular columns, common to all cells: a uniform chart angle for each polar
    pair (so its physical angle is that angle in degrees over gamma), box-uniform for an unpaired angle."""
    theta = rng.uniform(-np.pi, np.pi, size=(count, len(space.radius)))
    spare = rng.uniform(.001, .999, size=(count, len(space.free)))
    x = np.empty((count, len(space.keys)))
    x[:, space.angle] = np.rad2deg(theta) / space.gamma
    x[:, space.free] = space.lo[space.free] + (space.hi - space.lo)[space.free] * spare
    return x[:, space.angular]


def build(result, cut, seed):
    """{(concentration, side): designs} with one row per rejected lane, plus the space and the reject points."""
    space = Space(result["optimization_keys"], result["config"]["beamsplitter_gamma"])
    points = np.array([lane["final_bounded"] for lane in cut], dtype=np.float64)
    if points.shape != (len(cut), len(space.keys)) or not np.isfinite(points).all():
        raise ValueError("the rejected lanes do not hold one finite design each")
    scalar = ~space.angular
    box = space.lo[scalar], space.hi[scalar], space.logs[scalar]
    slack, upper = draws(points[:, scalar], *box, np.array(space.props)[scalar], seed)
    launches = matched(points[:, scalar], *box, np.random.default_rng([int(seed), 0xFACE]))
    angles = shared_angles(space, len(cut), np.random.default_rng([int(seed), 0xA61E]))
    designs = {}
    for density, side in CELLS.values():
        x = place(slack[density], upper[side], *box)
        if (density, side) in launches and not np.array_equal(x, launches[density, side]):
            raise RuntimeError("the replay of launch.matched no longer reproduces it; update draws()")
        full = np.empty_like(points)
        full[:, scalar], full[:, space.angular] = x, angles
        designs[density, side] = full
    return space, points, designs


def audit(space, designs):
    """Cells differ only in the factor varied: equal distances within a concentration, equal sides within a
    side rule, equal angles everywhere, no face in the zero cell."""
    f = {key: space.fractions(x) for key, x in designs.items()}
    keys = list(designs)
    for a in keys:
        for b in keys:
            if a[0] == b[0]:
                np.testing.assert_allclose(np.minimum(f[a], 1 - f[a]), np.minimum(f[b], 1 - f[b]), atol=1e-14)
            if a[1] == b[1]:
                np.testing.assert_array_equal(f[a] > .5, f[b] > .5)
    first = designs[keys[0]][:, space.angular]
    for key, x in designs.items():
        np.testing.assert_array_equal(x[:, space.angular], first)
        assert ((x > space.lo) & (x < space.hi)).all()
        if key[0] == "zero":
            assert np.minimum(f[key], 1 - f[key]).min() > EDGE * (1 - 1e-9)
    return hashlib.sha256(first.tobytes()).hexdigest()


def upper_share(space, x):
    """Share of nonangular coordinates above the middle of their range (log units for mass and length)."""
    f = space.fractions(x)
    props = np.array(space.props)[~space.angular]
    return {name: float((f[:, props == name] > .5).mean()) for name in sorted(set(props))}


def start_file(result, designs, provenance):
    return json.dumps(dict(schema=START_SCHEMA, topology_seed=result["topology_seed"], topology=result["topology"],
                           optimization_keys=result["optimization_keys"], provenance=provenance,
                           designs=designs.tolist()), allow_nan=False) + "\n"


def make(run, out, seed=None, force=False):
    result, cut, source = load_cut(run)
    seed = source["optimizer_seed"] if seed is None else int(seed)
    space, points, designs = build(result, cut, seed)
    if len(space.free):
        raise ValueError(f"{len(space.free)} angular coordinates have no polar partner; decide this case by hand")
    angles_sha = audit(space, designs)
    starts, _, receipt = uniform_starts((space.lo, space.hi), source["lanes"], source["optimizer_seed"])
    if receipt != result["library"]:
        raise ValueError("the run's starts are not uniform_starts of its optimizer seed")
    here = Path(__file__)
    sources = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
               for path in (here, here.with_name("space.py"), here.parents[1] / "gpt/launch.py",
                            here.parents[1] / "gpt/transport.py")}
    cells = {}
    for name, (density, side) in CELLS.items():
        x = designs[density, side]
        provenance = dict(kind="k1-cell", cell=name, concentration=density, side=side, seed=seed, edge=EDGE,
                          inset=INSET, fixed_upper=FIXED_UPPER if side == "fixed" else None, source=source,
                          generator="lab.valley_next.k1.make_cells", generator_sha256=sources)
        path = Path(out) / name / f"t{source['topology_seed']}.json"
        sha = write_once(path, start_file(result, x, provenance), force)
        file_starts(path, source["topology_seed"], (space.lo, space.hi), len(cut), space.keys)
        cells[name] = dict(file=f"{name}/{path.name}", sha256=sha, designs_sha256=hashlib.sha256(x.tobytes()).hexdigest(),
                           concentration=density, side=side, occupancy=space.occupancy(x),
                           upper_share=upper_share(space, x), flags=FLAGS.format(name=name, lanes=len(cut)))
    manifest = dict(schema=MANIFEST_SCHEMA, seed=seed, source=source, lanes=len(cut), parameters=len(space.keys),
                    nonangular=int((~space.angular).sum()), polar_pairs=len(space.radius), edge=EDGE, inset=INSET,
                    fixed_upper=FIXED_UPPER, shared_angles_sha256=angles_sha, numpy=np.__version__,
                    rejects=dict(occupancy=space.occupancy(points),
                                 upper_share_at_start=upper_share(space, starts[source["cut_lanes"]]),
                                 upper_share_at_cut=upper_share(space, points),
                                 feasible_at_cut=sum(bool(lane["final_feasible"]) for lane in cut),
                                 with_feasible_best=sum(lane["best_loss"] is not None for lane in cut)),
                    cells=cells, generator_sha256=sources)
    path = Path(out) / f"k1-manifest-t{source['topology_seed']}.json"
    write_once(path, json.dumps(manifest, indent=1, allow_nan=False) + "\n", force)
    return manifest, path


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("run", type=Path, help="directory of a finished --starts uniform run (result.json)")
    p.add_argument("--out", type=Path, default=OUT / "starts", help="starts directory to write into")
    p.add_argument("--seed", type=int, help="generator seed (default: the run's optimizer seed)")
    p.add_argument("--force", action="store_true", help="replace existing files that differ")
    a = p.parse_args(argv)
    manifest, path = make(a.run, a.out, a.seed, a.force)
    print(json.dumps(dict(manifest=str(path), topology=manifest["source"]["topology"], lanes=manifest["lanes"],
                          on_face={name: round(c["occupancy"]["all"]["lower"] + c["occupancy"]["all"]["upper"], 4)
                                   for name, c in manifest["cells"].items()})))


if __name__ == "__main__":
    main()

"""Sanitized input of the K1 agent cell: the rejects the algorithmic cells are built from, nothing else of the run.

    .venv/bin/python -m lab.valley_next.k1.export_rejects RUN_DIR [--out FILE] [--force]

Written fields: the topology and its seed, the parameter names with bounds, scale (linear, log, angular) and
chart pairing, and for each lane rejected at the first cut its design at the cut, the loss and feasibility of
that design, and its best feasible loss so far. Left out: the surviving lanes, everything after the cut, the
run's best and its curves, donor lineage and library, the run's path, and the optimizer seed and lane numbers
(with those the start points of all 192 lanes could be rebuilt). The output is built from named fields;
nothing is copied wholesale from result.json. The loss and feasibility fields go beyond what the algorithmic
cells use: those read the designs only.
"""
import argparse
import json
from pathlib import Path

from lab.valley.starts import START_SCHEMA
from lab.valley_next.k1.space import OUT, Space, load_cut, write_once

SCHEMA = "learn2design.k1.rejects.v2"
TOP = ("schema", "topology", "topology_seed", "cut", "beamsplitter_gamma", "parameters", "rejects", "start_file",
       "source")
LANE = ("design", "loss", "feasible", "best_feasible_loss")


def export(run):
    result, cut, source = load_cut(run)
    gamma = result["config"]["beamsplitter_gamma"]
    space = Space(result["optimization_keys"], gamma)
    rejects = [dict(design=[float(v) for v in lane["final_bounded"]],
                    loss=lane["final_loss"], feasible=lane["final_feasible"],
                    best_feasible_loss=lane["best_loss"]) for lane in cut]
    seed = source["topology_seed"]
    out = dict(
        schema=SCHEMA, topology=source["topology"], topology_seed=seed,
        cut=dict(queries_per_lane=source["cut_queries"], lanes_started=source["lanes"], lanes_rejected=len(cut),
                 rule="lanes ranked by best feasible loss after this many queries each; the worse half is listed",
                 starts="uniform inside the parameter box", loss="sensitivity loss plus power penalty at the "
                 "lane's current accepted design; best_feasible_loss is the lowest feasible sensitivity loss "
                 "the lane has seen, or null"),
        beamsplitter_gamma=gamma, parameters=space.parameters(), rejects=rejects,
        start_file=dict(schema=START_SCHEMA, lanes=len(cut), parameters=len(space.keys),
                        name=f"k1-agent-r<round>/t{seed}.json",
                        fields=["schema", "topology_seed", "optimization_keys", "designs", "provenance"]),
        source=dict(result_sha256=source["result_sha256"], dfbench_version=source["dfbench_version"]))
    assert tuple(out) == TOP and all(tuple(row) == LANE for row in rejects)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("run", type=Path, help="directory of a finished --starts uniform run (result.json)")
    p.add_argument("--out", type=Path, help="default: the K1 agent directory, rejects-t<topology_seed>.json")
    p.add_argument("--force", action="store_true", help="replace an existing file that differs")
    a = p.parse_args(argv)
    data = export(a.run)
    path = a.out or OUT / "agent" / f"rejects-t{data['topology_seed']}.json"
    sha = write_once(path, json.dumps(data, allow_nan=False) + "\n", a.force)
    print(json.dumps(dict(out=str(path), sha256=sha, topology=data["topology"], rejects=len(data["rejects"]),
                          parameters=len(data["parameters"]))))


if __name__ == "__main__":
    main()

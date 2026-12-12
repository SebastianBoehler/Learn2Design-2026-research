"""Check a K1 start file with the runner's own loader, without an evaluator.

    .venv/bin/python -m lab.valley_next.k1.validate START_FILE --rejects REJECTS_JSON

The bounds, parameter order, topology seed and lane count come from the rejects export. A file in a
``k1-agent-r<round>`` directory, or one that calls itself an agent's, must also carry the agent's accounting
in ``provenance``. Exit status 0 means the runner will accept the file and the accounting is complete.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np

from lab.valley.starts import file_starts
from lab.valley_next.k1.space import Space

AGENT_FIELDS = ("agent", "round", "rejects_sha256", "wall_seconds", "objective_evaluations", "inputs", "method")


def agent_problems(provenance, directory, rejects_sha256):
    """What an agent's file lacks; ``directory`` is the name of the folder the file sits in."""
    problems = [f"provenance.{key} is missing" for key in AGENT_FIELDS if provenance.get(key) is None]
    if provenance.get("kind") != "agent":
        problems.append("provenance.kind must be 'agent' for a file in an agent directory")
    match = re.fullmatch(r"k1-agent-r(\d+)", directory)
    number = provenance.get("round")
    if type(number) is not int or number < 1 or (match and number != int(match.group(1))):
        problems.append(f"provenance.round {number!r} must be a positive integer equal to the round of {directory!r}")
    if provenance.get("rejects_sha256") != rejects_sha256:
        problems.append("provenance.rejects_sha256 is not the sha256 of this rejects file")
    for key, kind in (("wall_seconds", (int, float)), ("objective_evaluations", (int,))):
        value = provenance.get(key)
        if value is not None and (isinstance(value, bool) or not isinstance(value, kind) or value < 0):
            problems.append(f"provenance.{key} must be a nonnegative number")
    return problems


def check(path, rejects_path):
    path = Path(path)
    raw = Path(rejects_path).read_bytes()
    rejects = json.loads(raw)
    space = Space([p["key"] for p in rejects["parameters"]], rejects["beamsplitter_gamma"])
    lanes = rejects["start_file"]["lanes"]
    designs, _, receipt = file_starts(path, rejects["topology_seed"], (space.lo, space.hi), lanes, space.keys)
    provenance = receipt["provenance"]
    problems = []
    if "optimization_keys" not in json.loads(path.read_bytes()):
        problems.append("optimization_keys is missing; copy the parameter keys in order")
    directory = path.resolve().parent.name
    if provenance.get("kind") == "agent" or re.fullmatch(r"k1-agent-r\d+", directory):
        problems += agent_problems(provenance, directory, hashlib.sha256(raw).hexdigest())
    wrapped = int((np.abs(designs[:, space.angle]) * space.gamma > 180.).sum())
    if wrapped:
        problems.append(f"{wrapped} polar angles lie outside the chart's canonical range (|angle| <= 180/gamma "
                        "degrees); the chart wraps them, so the design that runs differs from the file")
    duplicates = lanes - len({row.tobytes() for row in designs})
    if duplicates:
        problems.append(f"{duplicates} designs repeat another lane's design exactly")
    return dict(ok=not problems, problems=problems, file=str(path), sha256=receipt["sha256"], lanes=lanes,
                parameters=len(space.keys), kind=provenance.get("kind"), occupancy=space.occupancy(designs))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("start_file", type=Path)
    p.add_argument("--rejects", type=Path, required=True, help="output of lab.valley_next.k1.export_rejects")
    a = p.parse_args(argv)
    try:
        report = check(a.start_file, a.rejects)
    except (ValueError, OSError, KeyError) as error:
        report = dict(ok=False, problems=[f"{type(error).__name__}: {error}"], file=str(a.start_file))
    print(json.dumps(report, indent=1))
    return int(not report["ok"])


if __name__ == "__main__":
    raise SystemExit(main())

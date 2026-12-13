"""Run an agent-written start program (E6 of docs/research/2026-12-13-llm-optimizer-review.md) on one case.

The program defines ``generate(rejects, n, seed) -> n designs`` (lab/valley_next/k1/AGENT_TASK_PROG.md). It runs in
a separate isolated interpreter (``python -I``) with only the parsed rejects file as input, under a time limit, so
one program can be drawn on several cases and seeds with no new agent session. The output is written as a start
set ``k1-prog-<agent>-s<seed>/t<topology_seed>.json`` and checked with the runner's own loader.

    .venv/bin/python -m lab.valley_next.k1.run_program PROGRAM --rejects REJECTS --seed N --agent NAME \
        [--lanes 96] [--out DIR] [--report REPORT_JSON]
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from lab.valley.starts import START_SCHEMA, file_starts
from lab.valley_next.k1.space import OUT, Space, write_once

CHILD = r"""
import json, runpy, sys
program, rejects_path, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
rejects = json.loads(open(rejects_path).read())
designs = runpy.run_path(program)["generate"](rejects, n, seed)
sys.stdout.write(json.dumps([[float(v) for v in row] for row in designs]))
"""


def draw(program, rejects_path, n, seed, timeout=600):
    """The program's designs for one case and seed, from a fresh isolated interpreter."""
    program, rejects_path = Path(program).resolve(), Path(rejects_path).resolve()
    out = subprocess.run([sys.executable, "-I", "-c", CHILD, str(program), str(rejects_path), str(n), str(seed)],
                         capture_output=True, text=True, timeout=timeout, cwd=Path(program).resolve().parent)
    if out.returncode:
        raise RuntimeError(f"program failed: {out.stderr[-2000:]}")
    return json.loads(out.stdout)


def make(program, rejects_path, seed, agent, lanes=96, out=OUT / "starts", report=None, force=False):
    program, rejects_path = Path(program), Path(rejects_path)
    rejects_raw = rejects_path.read_bytes()
    rejects = json.loads(rejects_raw)
    designs = draw(program, rejects_path, lanes, seed)
    again = draw(program, rejects_path, lanes, seed)
    if designs != again:
        raise RuntimeError("the program is not deterministic for a fixed seed")
    keys = [p["key"] for p in rejects["parameters"]]
    space = Space(keys, rejects["beamsplitter_gamma"])
    accounting = json.loads(Path(report).read_text()) if report else {}
    provenance = dict(kind="agent-program", agent=agent, round=1, seed=int(seed), lanes=int(lanes),
                      program=str(program), program_sha256=hashlib.sha256(program.read_bytes()).hexdigest(),
                      rejects_sha256=hashlib.sha256(rejects_raw).hexdigest(), topology=rejects["topology"],
                      generator="lab.valley_next.k1.run_program", **{k: accounting[k] for k in
                      ("wall_seconds", "objective_evaluations", "inputs", "method") if k in accounting})
    name = f"k1-prog-{agent}-s{int(seed)}" + (f"-n{int(lanes)}" if int(lanes) != 96 else "")  # 96 = K1 lane count
    path = Path(out) / name / f"t{rejects['topology_seed']}.json"
    text = json.dumps(dict(schema=START_SCHEMA, topology_seed=rejects["topology_seed"], topology=rejects["topology"],
                           optimization_keys=keys, provenance=provenance, designs=designs), allow_nan=False) + "\n"
    sha = write_once(path, text, force)
    file_starts(path, rejects["topology_seed"], (space.lo, space.hi), int(lanes), space.keys)
    return dict(file=str(path), start_file=name, sha256=sha, topology=rejects["topology"], lanes=int(lanes),
                program_sha256=provenance["program_sha256"])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("program", type=Path)
    p.add_argument("--rejects", type=Path, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--agent", required=True, help="short name used in the start set name, e.g. gpt or fable")
    p.add_argument("--lanes", type=int, default=96)
    p.add_argument("--out", type=Path, default=OUT / "starts")
    p.add_argument("--report", type=Path, help="the agent's accounting JSON (wall_seconds, inputs, method, ...)")
    p.add_argument("--force", action="store_true")
    a = p.parse_args(argv)
    print(json.dumps(make(a.program, a.rejects, a.seed, a.agent, a.lanes, a.out, a.report, a.force)))


if __name__ == "__main__":
    main()

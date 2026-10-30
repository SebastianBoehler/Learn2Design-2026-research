"""Finesse loss under several element orderings of the same model (runs in .venv-finesse).

Identical physics, different sparse-matrix ordering: the spread is KLU round-off at the design point.

    .venv-finesse/bin/python -m lab.finesse_check.orderings NAME... [--n 6]
"""

import argparse
import json
from pathlib import Path

import numpy as np

from lab.finesse_check.compare import evaluate

REF = Path("lab/finesse_check/out/ref")


def shuffled(ref, rng):
    out = dict(ref, setups=[])
    for s in ref["setups"]:
        names = list(s["nodes"])
        rng.shuffle(names)
        dets = [n for n in s["nodes"] if s["nodes"][n]["component"] == "detector"]
        names = [n for n in names if n not in dets] + dets  # keep diode0 - diode1 order
        edges = list(s["edges"])
        rng.shuffle(edges)
        out["setups"].append(dict(nodes={n: s["nodes"][n] for n in names}, edges={e: s["edges"][e] for e in edges}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="+")
    ap.add_argument("--n", type=int, default=6)
    a = ap.parse_args()
    for name in a.names:
        ref = json.loads((REF / f"{name}.json").read_text())
        voy = evaluate(json.loads((REF / f"voyager-{ref.get('band') or 'broadband'}.json").read_text()))["sens"]
        rng = np.random.default_rng(0)
        losses = [float(np.mean(np.log10(evaluate(shuffled(ref, rng))["sens"] / voy))) for _ in range(a.n)]
        row = dict(name=name, loss_diff=ref["loss"], losses_fin_shuffled=losses)
        print(json.dumps(row), flush=True)
        with open("lab/finesse_check/out/orderings.jsonl", "a") as fh:
            fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()

"""DX1 wave job files (docs/research/2026-11-30-dx1-protocol.md): .venv/bin/python lab/dx1/plan.py w1 ROWS BUDGET"""
import sys
from pathlib import Path

PLAN = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2/data/dx1-20261130/plan"
CASES = {"c1": 23618854, "c2": 1163171564, "c3": 872225868, "c4": 1213347751, "c5": 18242685, "c6": 625039343,
         "c7": 837922359, "c8": 754262408, "c9": 611496581, "c10": 1982520823}
ARMS = {  # name: opt.py flags
    "bp-u": "--chart box --power proj --start uniform",
    "bn-u": "--chart box --power pen --start uniform",
    "sp-u": "--chart sig --power proj --start uniform",
    "sn-u": "--chart sig --power pen --start uniform",
    "bp-x": "--chart box --power proj --start xuniform",
    "bp-b": "--chart box --power proj --start bimodal",
    "sn-x": "--chart sig --power pen --start xuniform",
    "bp-d": "--chart box --power proj --start xuniform --designs @DONORS --donor-rows 16 --donor-noise 0.02",
}
NODES = {"A": ["bp-u", "bn-u", "sp-u", "sn-u"], "B": ["bp-x", "bp-b", "sn-x", "bp-d"], "F": ["bp-x", "sn-x"]}


def line(wave, arm, case, rows, budget, seed=0):
    return (f"{wave}-{arm}-{case}-s{seed} {int(budget) + 1500} --topology-seed {CASES[case]} --budget {budget} "
            f"--rows {rows} --round-steps 4000 --keep 0.25 --seed {seed} {ARMS[arm]}")


def w1(rows, budget):
    PLAN.mkdir(parents=True, exist_ok=True)
    for case in ("c10", "c2", "c8", "c1"):
        for node in ("A", "B"):
            (PLAN / f"w1-{node}-{case}.txt").write_text("".join(line("w1", a, case, rows, budget) + "\n"
                                                                for a in NODES[node]))
    for case in ("c3", "c4", "c5", "c6", "c7", "c9"):
        (PLAN / f"w1-F-{case}.txt").write_text("".join(line("w1", a, case, rows, budget) + "\n" for a in NODES["F"]))
    print(sorted(p.name for p in PLAN.glob("w1-*.txt")))


if __name__ == "__main__":
    {"w1": lambda: w1(int(sys.argv[2]), int(sys.argv[3]))}[sys.argv[1]]()

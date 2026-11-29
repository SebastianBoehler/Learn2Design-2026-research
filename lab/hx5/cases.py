"""HX5 topology sets (docs/research/2026-11-29-hx5-protocol.md). Keys are "<case>-s<optimizer seed>".

SCREEN  : HX4's 12 development topologies (R3 c1-c5, c7-c9; HX1 fresh set 1 fx-c1..c4), optimizer seed 1, 1200 s.
CONFIRM : HX2's fresh set 2 (tx-c1..c10; never used for selection in HX3/HX4), optimizer seeds 1 and 2, 1800 s.
HOLDOUT : HX4's fresh set 4 (f4-c1..c10), optimizer seeds 1 and 2, 1800 s; untouched until the final test.
"""
import json
from pathlib import Path

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
DEV_FILE = F2 / "data/hx4-20261128/dev-cases.json"
CONFIRM_FILE = F2 / "data/hx2-20261127/test-cases.json"
HOLDOUT_FILE = F2 / "data/hx4-20261128/fresh4-cases.json"
CASE_FILES = (DEV_FILE, CONFIRM_FILE, HOLDOUT_FILE)  # every orbit here is excluded from the training data
SCREEN_BUDGET, CONFIRM_BUDGET, HOLDOUT_BUDGET = 1200, 1800, 1800


def _cases(p):
    return [(c["case"], int(c["topology_seed"])) for c in json.loads(p.read_text())["cases"]]


def runs(stage):
    """[(key, case, topology seed, optimizer seed)] for 'screen', 'confirm' or 'holdout'."""
    src, seeds = dict(screen=(DEV_FILE, (1,)), confirm=(CONFIRM_FILE, (1, 2)), holdout=(HOLDOUT_FILE, (1, 2)))[stage]
    return [(f"{c}-s{o}", c, t, o) for c, t in _cases(src) for o in seeds]


def budget(stage):
    return dict(screen=SCREEN_BUDGET, confirm=CONFIRM_BUDGET, holdout=HOLDOUT_BUDGET)[stage]

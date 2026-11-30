"""PB1 runner plumbing and readout helpers (no engine, no GPU)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".journal/day-review-20261011/fused2"))

from lab.pb1 import pb1_runner as R  # noqa: E402
from lab.pb1 import readout as RO  # noqa: E402
from lab.pb1.check0 import n_circulators  # noqa: E402

BASE = ["--topology-seed", "7", "--optimizer-seed", "3", "--out", "x", "--budget", "14400", "--k-steps", "32",
        "--commit-rows", "4", "--eval-equivalent", "--library", "assets/lib-v5.json"]


def test_parse_requires_final_official_margin():
    with pytest.raises(SystemExit):
        R.parse(BASE + ["--stage-margins", "2,1.4"])
    a = R.parse(BASE + ["--stage-margins", "2:1.4:1"])
    assert a.margins == [2.0, 1.4, 1.0]
    assert R.parse(BASE).margins == [1.0, 1.0, 1.0]
    assert R.parse(BASE + ["--stage-margins", "6_2_1"]).margins == [6.0, 2.0, 1.0]


def test_parse_leaves_startup_room():
    with pytest.raises(SystemExit):
        R.parse(BASE + ["--explore-frac", "0.9", "--stage-frac", "0.1"])


def test_explore_cmd_relaxed_resonant():
    a = R.parse(BASE + ["--explore-margin", "4", "--sampler", "resonant", "--natives", "200"])
    c = R.explore_cmd(a, Path("o"))
    assert c[c.index("--power-margin") + 1] == "4.0"
    assert c[c.index("--library") + 1] == "assets/lib-empty.json"
    assert c[c.index("--start-sampler") + 1] == "resonant"
    assert c[c.index("--budget") + 1] == str(round(0.5833 * 14400))
    assert "--dump-top" in c and "--eval-equivalent" in c


def test_explore_cmd_control_library():
    a = R.parse(BASE)
    c = R.explore_cmd(a, Path("o"))
    assert "--power-margin" not in c and "--start-sampler" not in c
    assert c[c.index("--library") + 1] == "assets/lib-v5.json"


def test_stage_cmd_is_child_with_margin():
    a = R.parse(BASE + ["--stage-margins", "6,2,1"])
    c = R.stage_cmd(a, 6.0, "d.jsonl", "s0")
    assert c[c.index("--child-margin") + 1] == "6.0"
    assert c[c.index("--budget") + 1] == str(round(0.0833 * 14400))


def test_combine_counts_only_official_phases(tmp_path):
    for name, x in (("explore", [9.0]), ("stage0-m2", [8.0]), ("stage1-m1", [7.0])):
        (tmp_path / name).mkdir()
        (tmp_path / name / "result.json").write_text(json.dumps(dict(best_bounded=x)))
    phases = [dict(name="explore", margin=4.0, status="success", curve=[[10, -2.0]], offset=0.0),
              dict(name="stage0-m2", margin=2.0, status="success", curve=[[5, -1.5]], offset=100.0),
              dict(name="stage1-m1", margin=1.0, status="success", curve=[[3, -0.5], [9, -0.7]], offset=200.0)]
    best, x, curve, src = R.combine(None, phases, tmp_path)
    assert best == -0.7 and src == "stage1-m1" and x == [7.0]
    assert curve == [[203.0, -0.5], [209.0, -0.7]]


def test_combine_k1_includes_explore(tmp_path):
    for name in ("explore", "stage0-m1"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "result.json").write_text(json.dumps(dict(best_bounded=[name])))
    phases = [dict(name="explore", margin=1.0, status="success", curve=[[10, -0.6]], offset=0.0),
              dict(name="stage0-m1", margin=1.0, status="success", curve=[[5, -0.5], [7, -0.65]], offset=100.0)]
    best, x, curve, src = R.combine(None, phases, tmp_path)
    assert best == -0.65 and x == ["stage0-m1"] and curve == [[10.0, -0.6], [107.0, -0.65]]


def test_cell_share_and_circulators():
    topo = "EAAAAAAAA-LLLLLLLLLLLL"  # cell 11 is a circulator
    assert n_circulators(topo) == 1
    diag = dict(hard_MW=[["ml11", 3.0], ["mr22", 1.0], ["m10", 4.0]])
    assert RO.cell_share(diag, topo) == pytest.approx(3.0 / 8.0)


def test_boot_wins():
    b = RO.boot([-0.1, -0.2, 0.05])
    assert b["wins"] == 2 and b["n"] == 3 and b["lo"] <= b["mean"] <= b["hi"]

"""Probe and refine (--allocation probe): basin selection, phase switch and argument checks."""
import math
from types import SimpleNamespace

import numpy as np
import pytest

from lab.valley.lanes import Allocation
from lab.valley.probe import PROBE, ProbeAllocation, select_basins
from lab.valley.runner import MAX_LANES, main, parser, probe_problem

BOUNDS = (np.zeros(3), np.full(3, 10.))


def _lane(number, best, x, current=0.):
    sample = SimpleNamespace(x=np.asarray(x, dtype=float))
    return SimpleNamespace(number=number, queries=0, state="active", streak=0,
                           best_loss=best, best=sample if math.isfinite(best) else None,
                           current=SimpleNamespace(x=np.asarray(x, dtype=float), loss=current))


def test_basins_follow_coarse_rank_and_skip_near_duplicates():
    lanes = [_lane(0, -.9, [1, 1, 1]), _lane(1, -.95, [1.01, 1, 1]),  # same basin, lane 1 is deeper
             _lane(2, -.5, [8, 8, 8]), _lane(3, math.inf, [5, 5, 5], current=.3), _lane(4, -.7, [3, 3, 3])]
    chosen, gap = select_basins(lanes, 3, separation=.01, bounds=BOUNDS)
    assert [lane.number for lane, _ in chosen] == [1, 4, 2]
    # the closest chosen pair is lanes 1 (unit .101, .1, .1) and 4 (.3, .3, .3)
    assert gap == pytest.approx(np.sqrt(np.mean((np.array([.101, .1, .1]) - .3) ** 2)))
    # with no separation the duplicate counts; a never-feasible lane fills in last, from its current point
    chosen, _ = select_basins(lanes, 5, separation=0., bounds=BOUNDS)
    assert [lane.number for lane, _ in chosen] == [1, 0, 4, 2, 3]
    assert np.array_equal(chosen[-1][1], [5, 5, 5])


def test_probe_switches_to_fresh_refine_lanes_once_every_probe_lane_is_done():
    probes = [_lane(i, v, [i, i, i]) for i, v in enumerate([-.2, -.8, .4, -.6, -.1, .9, -.3, .2])]
    spawned = []

    def spawn(sources):
        made = [_lane(100 + k, math.inf, x) for k, (_, x, _) in enumerate(sources)]
        spawned.extend((src.number, copy) for src, _, copy in sources)
        return made

    alloc = ProbeAllocation(probes, probe_queries=40, probe_rungs=(10,), basins=2, separation=0.,
                            per_basin=2, bounds=BOUNDS, spawn=spawn,
                            refine=lambda lanes: Allocation(lanes, (), 0, "total"))
    assert alloc.phase == "probe" and len(alloc.active) == 8
    for lane in probes:
        lane.queries = 10
    events = alloc.advance(1.)
    assert events[0]["phase"] == "halving" and events[0]["stage"] == "probe" and len(alloc.active) == 4
    assert alloc.phase == "probe"
    for lane in alloc.active:
        lane.queries = 40
    events = alloc.advance(2.)
    basins = [e for e in events if e["phase"] == "basins"]
    assert alloc.phase == "refine" and len(basins) == 1
    # ranking uses every probe lane, including the ones paused at the coarse rung
    assert [b["lane"] for b in basins[0]["basins"]] == [1, 3]
    assert spawned == [(1, 0), (1, 1), (3, 0), (3, 1)]
    assert [lane.number for lane in alloc.active] == [100, 101, 102, 103]
    assert basins[0]["probe_queries"] == 4 * 10 + 4 * 40 and basins[0]["reason"] == "queries"


def test_probe_clock_limit_ends_the_stage_with_lanes_short_of_their_queries():
    probes = [_lane(i, v, [i, i, i]) for i, v in enumerate([-.2, -.8, .4, -.6])]
    alloc = ProbeAllocation(probes, probe_queries=40, probe_rungs=(), basins=2, separation=0., per_basin=1,
                            bounds=BOUNDS, spawn=lambda s: [_lane(9, math.inf, x) for _, x, _ in s],
                            refine=lambda lanes: Allocation(lanes, (), 0, "total"), deadline=100.)
    for lane in probes:
        lane.queries = 5
    assert not any(e["phase"] == "basins" for e in alloc.advance(99.)) and alloc.phase == "probe"
    events = alloc.advance(100.)
    basins = [e for e in events if e["phase"] == "basins"][0]
    assert basins["reason"] == "clock" and [b["lane"] for b in basins["basins"]] == [1, 3]
    assert {lane.state for lane in probes} == {"probe_clock"} and alloc.phase == "refine"


def test_invalid_starts_are_never_chosen_as_basins():
    lanes = [_lane(0, math.inf, [1, 1, 1], current=.1), _lane(1, math.inf, [2, 2, 2], current=.2)]
    lanes[0].state = "invalid_start"
    chosen, _ = select_basins(lanes, 2, 0., BOUNDS)
    assert [lane.number for lane, _ in chosen] == [1]


def test_spawn_makes_fresh_full_lanes_at_the_endpoint_and_jitters_only_copies():
    from lab.tests.test_valley_chart import chart_fixture
    from lab.valley.runner import Run
    chart = chart_fixture()
    args = SimpleNamespace(optimizer_seed=3, basin_jitter=.05, eig_update="secular", step="valley",
                           roughness_scatter=0.)
    run = Run(args, dict(phase_log=[], curve=[], curve_queries=[]))
    run.chart = chart
    y0 = np.full(chart.low.size, 2.)
    x = np.asarray(chart.forward(y0))
    source = SimpleNamespace(number=7)
    made = run.spawn([(source, x, 0), (source, x, 1)])
    assert [lane.number for lane in made] == [0, 1] and {lane.fidelity for lane in made} == {"full"}
    assert [lane.source for lane in made] == [[7, 0], [7, 1]]
    assert np.allclose(np.asarray(chart.forward(made[0].y)), x, atol=1e-12)
    assert not np.allclose(made[1].y, made[0].y) and made[0].step is not made[1].step
    assert made[0].current is None and made[0].queries == 0


def test_every_valley_module_the_runner_imports_is_deployed():
    import json
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    imported = set(re.findall(r"from lab\.valley\.(\w+) import", (root / "lab/valley/runner.py").read_text()))
    project = json.loads((root / "lab/agentkit/project.json").read_text())

    def maps(node):
        if isinstance(node, dict):
            if "src/pkg/lab/valley/runner.py" in node:
                yield node
            for value in node.values():
                yield from maps(value)
    found = list(maps(project))
    assert len(found) >= 2
    for deploy in found:
        assert {f"src/pkg/lab/valley/{m}.py" for m in imported} <= set(deploy), imported


def test_coarse_halving_ranks_never_feasible_lanes_by_current_loss():
    lanes = [_lane(i, math.inf, [i, i, i], current=c) for i, c in enumerate([.9, .1, .5, -.2, .3, .7])]
    alloc = ProbeAllocation(lanes, probe_queries=40, probe_rungs=(10,), basins=1, separation=0., per_basin=1,
                            bounds=BOUNDS, spawn=lambda s: [], refine=lambda l: Allocation(l, (), 0, "total"))
    for lane in lanes:
        lane.queries = 10
    alloc.advance(0.)
    assert sorted(lane.number for lane in alloc.active) == [1, 2, 3, 4]


def test_probe_arguments_are_filled_and_checked():
    a = parser().parse_args(["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "60", "--out", "x",
                             "--allocation", "probe", "--lanes", "64"])
    assert probe_problem(a, MAX_LANES) is None
    assert (a.probe_queries, a.probe_rungs, a.basins, a.per_basin) == (2000, (500, 1000), 24, 1)
    for bad in (["--probe-rungs", "500:2000"], ["--probe-seconds", "60"], ["--probe-seconds", "0"], ["--basins", "65"], ["--per-basin", "2"], ["--nfreq", "10"],
                ["--basin-separation", "-1"]):
        a = parser().parse_args(["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "60", "--out", "x",
                                 "--allocation", "probe", "--lanes", "64", *bad])
        assert probe_problem(a, MAX_LANES), bad
    a = parser().parse_args(["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "60", "--out", "x",
                             "--allocation", "probe", "--lanes", "64", "--per-basin", "2", "--basin-jitter", ".05"])
    assert probe_problem(a, MAX_LANES) is None
    assert set(PROBE) >= {"probe_queries", "basins"}


@pytest.mark.parametrize("extra", [["--basins", "4"], ["--probe-queries", "100"]])
def test_probe_flags_are_refused_outside_probe(tmp_path, extra):
    with pytest.raises(SystemExit):
        main(["--topology-seed", "1", "--optimizer-seed", "2", "--budget", "60", "--out", str(tmp_path / "r"),
              *extra])
    assert not (tmp_path / "r").exists()

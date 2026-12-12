"""Start files for the VALLEY-inspired runner (``--starts file --start-file NAME``)."""
import hashlib
import json
import re
from types import SimpleNamespace

import numpy as np
import pytest

from lab.valley import runner
from lab.valley.chart import Chart
from lab.valley.starts import START_SCHEMA, file_starts, pair_key, start_file_path, uniform_starts

PAIRS = [("ml11", "reflectivity"), ("ml11", "tuning"), ("ml11sus", "mass"), ("boundary10", "power")]
BOUNDS = (np.array([1e-12, -360., .01, 0.]), np.array([1 - 1e-12, 360., 200., 200.]))
KEYS = list(map(pair_key, PAIRS))
FLAG_CHARACTERS = re.compile(r"[A-Za-z0-9._=:\ -]*")  # lab/agentkit/slurm/submit.sh


def write(path, designs=None, **changes):
    designs = [[.5, 10., 1., 20.], [.9, -30., 150., .2], [.1, 80., .02, 199.]] if designs is None else designs
    data = dict(schema=START_SCHEMA, topology_seed=7, optimization_keys=KEYS, designs=designs,
                provenance=dict(kind="test"))
    data.update(changes)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({k: v for k, v in data.items() if v is not None}))
    return path


def test_a_valid_file_is_returned_unchanged_with_its_hash_and_provenance(tmp_path):
    path = write(tmp_path / "a.json")
    designs, lineage, receipt = file_starts(path, 7, BOUNDS, 3, KEYS)
    assert designs.dtype == np.float64 and designs.tolist() == json.loads(path.read_text())["designs"]
    assert lineage == [] and receipt["kind"] == "file" and receipt["provenance"] == dict(kind="test")
    assert receipt["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest() and receipt["lanes"] == 3
    file_starts(write(tmp_path / "b.json", optimization_keys=None), 7, BOUNDS, 3, KEYS)  # the key list is optional


@pytest.mark.parametrize("changes, message", [
    (dict(topology_seed=8), "topology_seed"),
    (dict(topology_seed="7"), "topology_seed"),
    (dict(schema="other"), "schema"),
    (dict(provenance=None), "provenance"),
    (dict(optimization_keys=KEYS[::-1]), "optimization_keys"),
    (dict(designs=[[.5, 10., 1., 20.]] * 2), "3 x 4"),                             # lane count
    (dict(designs=[[.5, 10., 1.]] * 3), "3 x 4"),                                  # parameter count
    (dict(designs=[[.5, 10., 1., 20.], [.5, 10., 1.], [.5, 10., 1., 20.]]), "3 x 4"),  # ragged
    (dict(designs=[[".5", "10", "1", "20"]] * 3), "numbers"),
    (dict(designs=[[.5, 10., 1., float("nan")]] * 3), "nonfinite"),
    (dict(designs=[[.5, 10., 1., float("inf")]] * 3), "nonfinite"),
    (dict(designs=[[.5, 10., .01, 20.]] * 3), "strictly inside"),                  # on the lower bound
    (dict(designs=[[.5, 360., 1., 20.]] * 3), "strictly inside"),                  # on the upper bound
    (dict(designs=[[1.5, 10., 1., 20.]] * 3), "strictly inside"),
])
def test_invalid_files_are_refused(tmp_path, changes, message):
    path = write(tmp_path / "bad.json", **changes)
    with pytest.raises(ValueError, match=message):
        file_starts(path, 7, BOUNDS, 3, KEYS)


@pytest.mark.parametrize("name", ["a/b.json", "../b.json", "..", ".", "", ".hidden.json", "a,b.json", "a b.json",
                                  "a\\b.json", "/abs.json", "a:b.json"])
def test_names_with_separators_are_refused(name, tmp_path):
    with pytest.raises(ValueError, match="bare name"):
        start_file_path(name, 7, tmp_path)


def test_names_resolve_inside_the_starts_directory(tmp_path, monkeypatch):
    assert start_file_path("k1-a.json", 7, tmp_path) == tmp_path / "k1-a.json"
    assert start_file_path("k1-high-learned", 7, tmp_path) == tmp_path / "k1-high-learned" / "t7.json"
    monkeypatch.setenv("VALLEY_STARTS", str(tmp_path / "env"))
    assert start_file_path("k1-a.json", 7) == tmp_path / "env" / "k1-a.json"
    flags = "--starts file --start-file k1-high-learned --lanes 96 --rungs 500:1000 --finalist-queries 2000"
    assert FLAG_CHARACTERS.fullmatch(flags) and "," not in flags


BASE = ["--topology-seed", "7", "--optimizer-seed", "2", "--budget", "10"]


@pytest.mark.parametrize("extra", [
    ["--starts", "file"],
    ["--start-file", "a.json"],                        # without --starts file
    ["--starts", "file", "--start-file", "x/a.json"],
    ["--starts", "file", "--start-file", "missing.json"],
    ["--starts", "file", "--start-file", "missing-set"],
])
def test_runner_refuses_bad_start_file_arguments_before_any_work(tmp_path, monkeypatch, extra):
    monkeypatch.setenv("VALLEY_STARTS", str(tmp_path / "starts"))
    with pytest.raises(SystemExit):
        runner.main(BASE + ["--out", str(tmp_path / "run")] + extra)
    assert not (tmp_path / "run").exists()


def _setup(monkeypatch, argv):
    """Run.setup against a stand-in objective: no simulator, the real chart, lanes and seeds."""
    objective = SimpleNamespace(bounds=BOUNDS, optimization_pairs=PAIRS,
                                _problem=SimpleNamespace(topology_string="TEST"))
    monkeypatch.setattr(runner, "make_objective", lambda *a: (objective, dict(name="stand-in")))
    monkeypatch.setattr(runner, "Evaluator", lambda obj, gamma: SimpleNamespace(chart=Chart(PAIRS, BOUNDS, gamma)))
    a = runner.parser().parse_args(BASE + ["--out", "unused", "--lanes", "3"] + argv)
    if a.starts == "file":
        a.start_path = start_file_path(a.start_file, a.topology_seed)
    run = runner.Run(a, dict(phase_log=[], curve=[], curve_queries=[]))
    run.setup()
    return run


def test_file_starts_become_lanes_in_file_order_with_the_usual_lane_streams(tmp_path, monkeypatch):
    monkeypatch.setenv("VALLEY_STARTS", str(tmp_path))
    path = write(tmp_path / "k1-set" / "t7.json")
    run = _setup(monkeypatch, ["--starts", "file", "--start-file", "k1-set"])
    expected = run.chart.inverse(np.array(json.loads(path.read_text())["designs"]))
    assert np.array_equal(np.stack([lane.y for lane in run.lanes]), expected)
    assert run.result["initial_y_sha256"] == hashlib.sha256(expected.tobytes()).hexdigest()
    library = run.result["library"]
    assert library["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest() and library["provenance"]["kind"] == "test"
    assert run.result["donors"] == [] and [lane.fidelity for lane in run.lanes] == ["full"] * 3
    # the chart reproduces the file's designs, so the lanes start where the file says
    assert np.allclose(np.asarray(run.chart.batch_forward(expected)), json.loads(path.read_text())["designs"])
    # lane generators depend on the optimizer seed and lane index only: the same streams as a uniform run
    uniform = _setup(monkeypatch, ["--starts", "uniform"])
    for a, b in zip(run.lanes, uniform.lanes, strict=True):
        assert a.rng.bit_generator.state == b.rng.bit_generator.state


def test_uniform_starts_are_unchanged_by_the_file_option(monkeypatch):
    run = _setup(monkeypatch, ["--starts", "uniform"])
    expected = run.chart.inverse(uniform_starts(BOUNDS, 3, 2)[0])
    assert run.result["initial_y_sha256"] == hashlib.sha256(expected.tobytes()).hexdigest()
    assert run.result["library"] == dict(kind="uniform", seed=2, margin=0.001)
    streams = np.random.SeedSequence(2).spawn(3)
    for lane, seed in zip(run.lanes, streams, strict=True):
        assert lane.rng.bit_generator.state == np.random.default_rng(seed).bit_generator.state

"""K1 tooling: the matched start cells, the agent's sanitized input and the start-file check."""
import json

import jax
import numpy as np
import pytest

from lab.valley.starts import file_starts, start_file_path, uniform_starts
from lab.valley_next.gpt.launch import EDGE, matched
from lab.valley_next.k1 import export_rejects, make_cells, validate
from lab.valley_next.k1.space import RESULT_SCHEMA, Space, load_cut, write_once

KEYS = ["'ml11'|'reflectivity'", "'ml11'|'tuning'", "'ml11sus'|'mass'", "'center12'|'reflectivity'",
        "'center12'|'tuning'", "'center12sus'|'mass'", "'boundary10'|'power'", "'m10_ml11'|'length'",
        "'boundary24'|'db'", "'boundary24'|'angle'", "['a_b', 'length']|['c_d', 'length']"]
jax.config.update("jax_enable_x64", True)  # as lab.valley.evaluator does for the runner
GAMMA = float(np.sqrt(2.))
SECRET = 123.456789  # stands for anything the agent must not see


def run_dir(tmp_path, lanes=192, rung=500, drift=5):
    """A stand-in uniform run: starts from uniform_starts, cut points displaced from them, every odd lane cut."""
    space = Space(KEYS, GAMMA)
    starts, _, receipt = uniform_starts((space.lo, space.hi), lanes, 9)
    rng = np.random.default_rng(drift)
    x = space.lo + (space.hi - space.lo) * rng.uniform(.001, .999, size=(lanes, len(KEYS)))
    cut = list(range(1, lanes, 2))
    entries = []
    for i in range(lanes):
        paused = i in cut
        entries.append(dict(lane=i, state="paused" if paused else "active", queries=rung if paused else 9000,
                            final_loss=float(i) / 10, final_feasible=bool(i % 3), final_bounded=x[i].tolist(),
                            best_query=7, best_loss=float(i) / 20 if i % 3 else None,
                            best_bounded=x[i].tolist() if paused else [SECRET] * len(KEYS)))
    result = dict(schema=RESULT_SCHEMA, status="success", task="r4-cX-s9", topology="TESTTOPO-X", topology_seed=77,
                  optimizer_seed=9, optimization_keys=KEYS, best=-SECRET, best_bounded=[SECRET] * len(KEYS),
                  curve=[[1., -SECRET]], curve_queries=[[1, -SECRET]], donors=[dict(donor="DONORTOPO")],
                  library=receipt, sources_sha256={"lab/valley/runner.py": "b999hash"},
                  config=dict(starts="uniform", allocation="halving", beamsplitter_gamma=GAMMA, lanes=lanes,
                              out="/runs/b999/r4-cX-s9", library="/libs/lib-v6.json"),
                  core=dict(source_sha256="abc", dfbench_version="0.3.3"),
                  phase_log=[dict(phase="starts", t=0.),
                             dict(phase="halving", t=1., queries_per_lane=rung, cut=cut[::-1],
                                  kept=[i for i in range(lanes) if i not in cut])],
                  lanes=entries)
    path = tmp_path / "run"
    path.mkdir(exist_ok=True)
    (path / "result.json").write_text(json.dumps(result))
    return path, result, space


def files(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*.json"))}


def test_cells_are_deterministic_and_change_with_the_seed(tmp_path):
    run, _, _ = run_dir(tmp_path)
    make_cells.make(run, tmp_path / "a")
    make_cells.make(run, tmp_path / "b")
    make_cells.make(run, tmp_path / "c", seed=10)
    a, b, c = (files(tmp_path / name) for name in "abc")
    assert a == b and set(a) == {f"{name}/t77.json" for name in make_cells.CELLS} | {"k1-manifest-t77.json"}
    assert len(make_cells.CELLS) == 6 and all(a[name] != c[name] for name in a)
    make_cells.make(run, tmp_path / "a")  # regenerating identical files is allowed
    with pytest.raises(SystemExit):
        make_cells.make(run, tmp_path / "a", seed=10)  # other content needs --force


def test_cells_share_everything_but_the_factor_varied(tmp_path):
    run, result, space = run_dir(tmp_path)
    _, cut, source = load_cut(run)
    assert source["cut_lanes"] == sorted(source["cut_lanes"]) and len(cut) == 96
    _, points, designs = make_cells.build(result, cut, seed=9)
    assert np.array_equal(points, [lane["final_bounded"] for lane in cut])
    scalar = ~space.angular
    reference = matched(points[:, scalar], space.lo[scalar], space.hi[scalar], space.logs[scalar],
                        np.random.default_rng([9, 0xFACE]))
    for key, x in reference.items():  # the four crossed cells are the reviewed sampler's output, bit for bit
        assert np.array_equal(designs[key][:, scalar], x)
    f = {key: space.fractions(x) for key, x in designs.items()}
    slack = {key: np.minimum(v, 1 - v) for key, v in f.items()}
    on_face = {key: float((v < EDGE).mean()) for key, v in slack.items()}
    for density, sides in (("observed", ("learned", "coin")), ("high", ("learned", "coin", "fixed"))):
        for side in sides[1:]:
            assert np.allclose(slack[density, sides[0]], slack[density, side], atol=1e-14)
            assert not np.array_equal(f[density, sides[0]] > .5, f[density, side] > .5)
    for side, densities in (("learned", ("observed", "high")), ("coin", ("zero", "observed", "high"))):
        for density in densities[1:]:
            assert np.array_equal(f[densities[0], side] > .5, f[density, side] > .5)
    assert on_face["zero", "coin"] == 0 and slack["zero", "coin"].min() > EDGE * (1 - 1e-9)
    assert on_face["observed", "coin"] < .5 < on_face["high", "coin"] and abs(on_face["high", "coin"] - .8) < .03
    # off the faces the zero cell and the face cells hold the same values
    off = slack["high", "coin"] >= EDGE * (1 - 1e-9)
    assert np.allclose(f["zero", "coin"][off], f["high", "coin"][off], atol=1e-14)
    angular = [x[:, space.angular] for x in designs.values()]
    assert all(np.array_equal(angular[0], other) for other in angular[1:])
    for x in designs.values():
        assert ((x > space.lo) & (x < space.hi)).all()
        # the runner's chart reproduces every coordinate, so each polar angle is in the chart's canonical range
        back = np.asarray(space.chart.batch_forward(space.chart.inverse(x)))
        assert np.allclose(back, x, rtol=1e-9, atol=1e-9)
    theta = np.deg2rad(designs["high", "coin"][:, space.angle]) * space.gamma
    assert np.abs(theta).max() <= np.pi and theta.std() > 1.  # spread over the whole circle
    assert sorted(space.gamma.tolist()) == sorted([2., GAMMA, 2.])  # mirror, beamsplitter, squeezer


def test_fixed_sides_follow_the_frozen_property_table_not_the_rejects(tmp_path):
    run, result, space = run_dir(tmp_path)
    _, cut, _ = load_cut(run)
    _, _, a = make_cells.build(result, cut, seed=9)
    other, changed, _ = run_dir(tmp_path, drift=6)  # other rejects, same seed
    _, cut_b, _ = load_cut(other)
    _, _, b = make_cells.build(changed, cut_b, seed=9)
    share = make_cells.upper_share(space, a["high", "fixed"])
    assert set(share) == set(make_cells.FIXED_UPPER)
    for prop, value in share.items():
        columns = sum(p == prop for p in space.props)
        assert abs(value - make_cells.FIXED_UPPER[prop]) < 4 * np.sqrt(.25 / (96 * columns))
    sides = [space.fractions(x["high", "fixed"]) > .5 for x in (a, b)]
    assert np.array_equal(sides[0], sides[1])  # the table and the seed set the sides; the rejects do not
    assert not np.array_equal(space.fractions(a["high", "learned"]) > .5, space.fractions(b["high", "learned"]) > .5)


def test_written_cells_load_through_the_runner_loader_and_the_manifest_matches(tmp_path):
    run, result, space = run_dir(tmp_path)
    manifest, path = make_cells.make(run, tmp_path / "starts")
    assert json.loads(path.read_text()) == manifest and manifest["lanes"] == 96 and manifest["polar_pairs"] == 3
    assert manifest["fixed_upper"] == make_cells.FIXED_UPPER and manifest["numpy"] == np.__version__
    rejects = manifest["rejects"]
    assert rejects["upper_share_at_start"]["mass"] > .95  # box-uniform masses lie above the log midpoint
    assert set(rejects["upper_share_at_cut"]) == set(make_cells.FIXED_UPPER)
    for name, cell in manifest["cells"].items():
        file = start_file_path(name, 77, tmp_path / "starts")
        designs, _, receipt = file_starts(file, 77, (space.lo, space.hi), 96, KEYS)
        assert receipt["sha256"] == cell["sha256"] and receipt["provenance"]["cell"] == name
        assert receipt["provenance"]["source"]["result_sha256"] == manifest["source"]["result_sha256"]
        assert space.occupancy(designs) == cell["occupancy"] and name in cell["flags"] and "," not in cell["flags"]
        assert cell["upper_share"] == make_cells.upper_share(space, designs)
    assert manifest["cells"]["k1-high-fixed"]["side"] == "fixed"


def test_cut_must_be_the_untouched_first_cut_of_a_uniform_run(tmp_path):
    run, result, _ = run_dir(tmp_path)
    result["lanes"][1]["queries"] = 501
    (run / "result.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="queried after"):
        load_cut(run)
    run, result, _ = run_dir(tmp_path)
    result["config"]["starts"] = "donors"
    (run / "result.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="uniform"):
        load_cut(run)


@pytest.mark.parametrize("lanes, rung", [(190, 500), (192, 1000), (384, 500)])
def test_cuts_the_batch_flags_cannot_run_are_refused(tmp_path, lanes, rung):
    run, _, _ = run_dir(tmp_path, lanes=lanes, rung=rung)
    with pytest.raises(ValueError, match="96 rejects of 192 lanes at 500"):
        make_cells.make(run, tmp_path / "starts")
    with pytest.raises(ValueError, match="96 rejects"):
        export_rejects.export(run)
    assert not (tmp_path / "starts").exists()


def test_a_run_with_other_starts_than_its_seed_gives_is_refused(tmp_path):
    run, result, _ = run_dir(tmp_path)
    result["library"]["margin"] = .01
    (run / "result.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="uniform_starts"):
        make_cells.make(run, tmp_path / "starts")


def test_export_holds_the_rejects_and_nothing_else_from_the_run(tmp_path):
    run, result, space = run_dir(tmp_path)
    data = export_rejects.export(run)
    text = json.dumps(data)
    cut = [result["lanes"][i] for i in range(1, 192, 2)]
    assert tuple(data) == export_rejects.TOP and len(data["rejects"]) == 96
    for row, lane in zip(data["rejects"], cut, strict=True):
        assert tuple(row) == export_rejects.LANE and row["design"] == lane["final_bounded"]
        assert (row["loss"], row["feasible"], row["best_feasible_loss"]) == (
            lane["final_loss"], lane["final_feasible"], lane["best_loss"])
    survivors = {repr(v) for lane in result["lanes"] if lane["state"] == "active" for v in lane["final_bounded"]}
    assert not any(value in text for value in survivors)
    for forbidden in (str(SECRET), "DONORTOPO", "lib-v6", "b999", "r4-cX", "best_bounded", "curve", "donors",
                      "library", "optimizer_seed", "kept", "phase_log", '"best"', '"lane"', '"seed"', "sources"):
        assert forbidden not in text
    assert [p["key"] for p in data["parameters"]] == KEYS
    scales = {p["property"]: p["scale"] for p in data["parameters"]}
    assert scales == dict(reflectivity="linear", tuning="angular", mass="log", power="linear", length="log",
                          db="linear", angle="angular")
    assert data["parameters"][0]["polar_partner"] == 1 and data["parameters"][1]["chart_gamma"] == 2.
    assert data["parameters"][4]["chart_gamma"] == GAMMA and data["parameters"][2]["polar_partner"] is None


def agent_file(tmp_path, rejects, directory="k1-agent-r1", **provenance):
    """A valid agent file made from a generated cell; ``provenance`` entries override, None removes."""
    data = json.loads((tmp_path / "starts/k1-high-coin/t77.json").read_text())
    sha = validate.hashlib.sha256(rejects.read_bytes()).hexdigest()
    fields = dict(kind="agent", agent="harness, model", round=1, rejects_sha256=sha, wall_seconds=12.5,
                  objective_evaluations=0, inputs=["rejects-t77.json"], method="hand-placed faces")
    fields.update(provenance)
    data["provenance"] = {k: v for k, v in fields.items() if v is not None}
    path = tmp_path / directory / "t77.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data))
    return path, data


def test_validation_accepts_cells_and_a_complete_agent_file(tmp_path):
    run, _, _ = run_dir(tmp_path)
    rejects = tmp_path / "rejects.json"
    write_once(rejects, json.dumps(export_rejects.export(run)) + "\n")
    make_cells.make(run, tmp_path / "starts")
    for name in make_cells.CELLS:
        report = validate.check(tmp_path / "starts" / name / "t77.json", rejects)
        assert report["ok"] and report["lanes"] == 96 and report["kind"] == "k1-cell"
    path, _ = agent_file(tmp_path, rejects)
    assert validate.check(path, rejects)["ok"] and validate.main([str(path), "--rejects", str(rejects)]) == 0


@pytest.mark.parametrize("directory, provenance, message", [
    ("k1-agent-r1", dict(kind="k1-cell"), "kind must be 'agent'"),          # an agent directory decides
    ("k1-agent-r1", dict(rejects_sha256=None), "rejects_sha256"),
    ("k1-agent-r1", dict(rejects_sha256="0" * 64), "rejects_sha256 is not"),
    ("k1-agent-r2", dict(), "round"),                                        # round 1 file in the round-2 set
    ("k1-agent-r1", dict(round="1"), "round"),
    ("k1-agent-r1", dict(wall_seconds=None), "wall_seconds is missing"),
    ("k1-agent-r1", dict(objective_evaluations=-1), "objective_evaluations"),
    ("k1-agent-r1", dict(method=None), "method is missing"),
    ("elsewhere", dict(agent=None), "agent is missing"),                     # kind 'agent' outside the directory
])
def test_validation_enforces_the_agent_accounting(tmp_path, directory, provenance, message):
    run, _, _ = run_dir(tmp_path)
    rejects = tmp_path / "rejects.json"
    write_once(rejects, json.dumps(export_rejects.export(run)) + "\n")
    make_cells.make(run, tmp_path / "starts")
    path, _ = agent_file(tmp_path, rejects, directory, **provenance)
    report = validate.check(path, rejects)
    assert not report["ok"] and any(message in p for p in report["problems"]), report["problems"]


def test_validation_names_design_problems(tmp_path):
    run, _, _ = run_dir(tmp_path)
    rejects = tmp_path / "rejects.json"
    write_once(rejects, json.dumps(export_rejects.export(run)) + "\n")
    make_cells.make(run, tmp_path / "starts")
    path, data = agent_file(tmp_path, rejects)
    data["designs"][0][1] = 170.  # a mirror tuning beyond 90 degrees is wrapped by the chart
    data["designs"][2] = data["designs"][3]
    del data["optimization_keys"]
    path.write_text(json.dumps(data))
    problems = validate.check(path, rejects)["problems"]
    assert any("canonical" in p for p in problems) and any("repeat" in p for p in problems)
    assert any("optimization_keys is missing" in p for p in problems)
    data["designs"] = data["designs"][:-1]
    path.write_text(json.dumps(data))
    assert validate.main([str(path), "--rejects", str(rejects)]) == 1

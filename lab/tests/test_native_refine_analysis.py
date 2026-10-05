"""Analytic data contracts for the independent CPU forecasting lane."""
import json
import hashlib
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest

from lab.native_refine_overnight.analysis_data import (
    CUTOFFS, cutoff_mean, finite_loss, flatten, metrics, predict, retrospective,
    timely_minimum, verify_prefix_invariance,
)
from lab.native_refine_overnight.analysis import collect, initialize, run, sha


def features(gain=.1):
    return dict(best_feasible_loss=1., improvement_previous_900s=gain,
        feasible_fraction_previous_900s=.5, evaluations_per_second_previous_900s=2.,
        remaining_fraction=.75)


def frozen_manifest():
    runs = []
    groups = [("historical_rank4", f"h{i}", [i]) for i in range(1, 7)]
    groups += [("current_N", "a", [1, 3]), ("current_N", "b", [4]),
               ("current_N", "c", [10, 20])]
    for cohort, group, targets in groups:
        for repeat, target in enumerate(targets):
            runs.append(dict(cohort=cohort, base_hash=group, raw=f"{cohort}/{group}/{repeat}",
                labels=[dict(cutoff_seconds=t, features=features(), target_additional_gain=target)
                        for t in CUTOFFS]))
    return dict(admitted=runs)


def test_mean_weights_bases_and_removes_all_repeat_cutoffs():
    rows = flatten(frozen_manifest())
    assert cutoff_mean(rows, "current_N", 3600) == 7.
    assert cutoff_mean(rows, "current_N", 3600, "a") == 9.5
    heldout = [r for r in retrospective(rows) if r["cohort"] == "current_N" and r["group"] == "a"]
    assert len(heldout) == 6
    assert all(r["predictions"]["cohort_mean"] == 9.5 for r in heldout)


def test_prefix_boundary_and_future_poison_cannot_leak():
    trace = [dict(seconds=t, losses=[loss], feasible=[True]) for t, loss in
             [(100, 5), (2700, 4), (3500, 3), (3600, 2), (3600.1, -999),
              (14400, -1000), (14401, -1e6)]]
    value = verify_prefix_invariance(trace, 3600)
    assert value["best_feasible_loss"] == 2
    assert value["improvement_previous_900s"] == 2
    assert value["evaluations_per_second_previous_900s"] == 2 / 900
    assert timely_minimum(trace) == -1000


def test_missing_past_feasibility_is_unforecastable():
    trace = [dict(seconds=3500, losses=[-2], feasible=[True])]
    assert verify_prefix_invariance(trace, 3600) is None
    assert predict(None, 3600, 1) is None


def test_canonical_nonfinite_losses_do_not_discard_other_finite_values():
    trace = [dict(seconds=100, losses=[None, "Infinity", "-Infinity", 5], feasible=[True] * 4),
             dict(seconds=2700, losses=[4], feasible=[True]),
             dict(seconds=3500, losses=[None, "Infinity", "-Infinity", -2], feasible=[True] * 4),
             dict(seconds=3600, losses=[-3], feasible=[True])]
    value = verify_prefix_invariance(trace, 3600)
    assert value["best_feasible_loss"] == -3
    assert value["improvement_previous_900s"] == 7
    assert timely_minimum(trace) == -3
    for invalid in ("NaN", "1.5", True, [], {}):
        with pytest.raises(ValueError, match="canonical signed infinity"):
            finite_loss(invalid)


def test_base_weighted_errors_and_threshold_denominators():
    rows = [dict(cohort="current_N", group=g, cutoff_seconds=3600, features=features(0.),
                 target=y, predictions=dict(zero=0., recent_rate=0., cohort_mean=.02))
            for g, y in [("a", .01), ("a", .03), ("b", .001)]]
    summaries = metrics(rows)
    zero = next(s for s in summaries if s["rule"] == "zero")
    assert zero["mae"] == pytest.approx((.02 + .001) / 2)
    diag = next(d for d in zero["thresholds"] if d["threshold"] == .01)
    assert (diag["false_negatives"], diag["positive_rows"], diag["missed_groups"]) == (2, 2, 1)
    assert diag["plateau_false_negatives"] == 2
    mean = next(s for s in summaries if s["rule"] == "cohort_mean")
    diag = next(d for d in mean["thresholds"] if d["threshold"] == .01)
    assert (diag["false_positives"], diag["negative_rows"]) == (1, 1)


def test_reject_duplicate_frozen_cutoffs():
    manifest = frozen_manifest()
    manifest["admitted"][0]["labels"][1] = manifest["admitted"][0]["labels"][0]
    with pytest.raises(ValueError, match="duplicate"):
        flatten(manifest)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


@pytest.fixture
def campaign(tmp_path):
    manifest = frozen_manifest()
    for entry in manifest["admitted"]:
        if entry["cohort"] == "current_N":
            entry.update(package_sha256="package", fork_sha256="fork")
    plan = dict(deadline="2000-01-01T10:00:00+02:00",
        analysis=dict(finalize_at="2000-01-01T09:45:00+02:00"),
        comparison=dict(reference_zip_sha256="package", budget_seconds=14400),
        cases=[dict(case=f"O{i}", base_hash=f"new{i}", topology_seed=i, optimizer_seed=i + 10)
               for i in range(1, 4)])
    save(tmp_path / "plan.json", plan)
    save(tmp_path / "analysis/cohort-manifest.json", manifest)
    required = ["runtime-policy.json", "repo/lab/campaigns/durable_artifacts.py",
                "repo/lab/round3_campaign/runtime.py", "packages/N.zip", "packages/NR.zip"]
    required += [f"repo/lab/native_refine_overnight/{name}.py" for name in
                 ("driver", "worker", "validation", "deployment", "dispatch", "analysis", "analysis_data", "analysis_plots")]
    required += [f"assignments/{stage}-{method}.json" for stage in ("mechanics", "O1", "O2", "O3")
                 for method in ("N", "NR")]
    for name in required:
        save(tmp_path / name, {})
    source_paths = ["plan.json", "analysis/cohort-manifest.json"] + required
    files = {name: sha(tmp_path / name) for name in source_paths}
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    save(tmp_path / "source-manifest.json", dict(files=files, source_sha256=source))
    return tmp_path


def seed_prefix(root, case, trace):
    directory = root / "results" / f"{case['case']}-N"
    save(directory / "runtime.json", dict(cpu_count=4))
    assignment = dict(case, arm=f"{case['case']}-N", method="N", package_sha256="package",
                      budget_seconds=14400, stop_seconds=14400)
    marker = dict(assignment=assignment, entry_eval_count=0, budget_seconds=14400,
                  package_sha256="package", source_sha256=json.loads((root / "source-manifest.json").read_text())["source_sha256"],
                  runtime_sha256=sha(directory / "runtime.json"))
    save(directory / "scored-start.json", marker)
    save(directory / "trace.json", dict(trace=trace))
    save(directory / "result.json", dict(execution=dict(status="preparing")))
    return directory, marker


def trace_rows(pairs):
    return [dict(seconds=t, losses=[loss], feasible=[True]) for t, loss in pairs]


def terminal(directory, marker, endpoint=-1):
    value = dict(status="feasible", score=endpoint, best_feasible_loss=endpoint)
    result = dict(assignment=marker["assignment"], source_sha256=marker["source_sha256"],
        execution=dict(status="returned"), returned_at_scored_seconds=14401,
        policy=dict(algorithm_fork=dict(fork_sha256="fork")), endpoint=value)
    save(directory / "result.json", result)
    save(directory / "validation.json", dict(status="validated", arm=marker["assignment"]["arm"],
        method="N", zip_sha256="package", source_sha256=marker["source_sha256"], endpoint=value))
    save(directory / "evidence.json", dict(files={name: sha(directory / name) for name in
         ("trace.json", "result.json", "runtime.json", "scored-start.json")}))


def test_live_prediction_then_exact_terminal_labels(campaign):
    plan = json.loads((campaign / "plan.json").read_text())
    prefix = trace_rows([(100, 5), (2700, 4), (3500, 3), (3600, 2)])
    directory, marker = seed_prefix(campaign, plan["cases"][0], prefix)
    plan, freeze, _ = initialize(campaign)
    assert freeze["current_N_cutoff_means"] == {str(t): 7. for t in CUTOFFS}
    assert freeze["before_new_outcomes"] is True
    assert freeze["initial_execution_states"]["O1"]["status"] == "preparing"
    cache = {}
    assert collect(campaign, plan["cases"][0], freeze, cache)["status"] == "pending"
    path = campaign / "analysis-results/predictions/O1-3600.json"
    first = json.loads(path.read_text())
    assert first["before_terminal_validation"] is True
    assert first["prediction_mode"] == "live_prefix"
    assert first["prefix_invariance_verified"] is True
    complete = prefix + trace_rows([(6300, 2), (7200, 1), (9900, 1), (10800, 0),
                                   (14390, -1), (14401, -999)])
    save(directory / "trace.json", dict(trace=complete))
    terminal(directory, marker)
    state = collect(campaign, plan["cases"][0], freeze, cache)
    assert state["endpoint"] == -1
    assert json.loads(path.read_text()) == first
    result = run(campaign)
    assert result["status"] == "complete_with_prospective_gaps"
    assert len(result["prospective_gaps"]) == 6
    observed = [r["target"] for r in result["prospective_rows"] if r["status"] == "evaluated"]
    assert observed == [3, 2, 1]
    first_row = result["prospective_rows"][0]
    assert first_row["calculated_before_terminal_validation"] is True
    assert first_row["prediction_mode"] == "live_prefix"
    assert json.loads((campaign / "analysis-results/complete.json").read_text())["prospective_gaps"] == 6


def test_changed_sealed_prefix_is_not_overwritten(campaign):
    plan, freeze, _ = initialize(campaign)
    prefix = trace_rows([(100, 5), (2700, 4), (3500, 3), (3600, 2)])
    directory, _ = seed_prefix(campaign, plan["cases"][0], prefix)
    collect(campaign, plan["cases"][0], freeze, {})
    prefix[2]["losses"] = [-5]
    save(directory / "trace.json", dict(trace=prefix))
    with pytest.raises(ValueError, match="sealed prediction prefix"):
        collect(campaign, plan["cases"][0], freeze, {})


def test_unvalidated_endpoint_never_becomes_forecast_truth(campaign):
    plan, freeze, _ = initialize(campaign)
    directory, marker = seed_prefix(campaign, plan["cases"][0],
        trace_rows([(100, 5), (2700, 4), (3500, 3), (3600, 2), (14400, -1)]))
    terminal(directory, marker, endpoint=-2)
    result = run(campaign)
    assert len(result["prospective_gaps"]) == 9
    assert result["states"]["O1"]["status"] == "unadmitted"
    assert "endpoint reconstruction" in result["states"]["O1"]["detail"]


def test_frozen_inputs_cannot_be_refit_on_restart(campaign):
    initialize(campaign)
    path = campaign / "analysis/cohort-manifest.json"
    manifest = json.loads(path.read_text())
    manifest["admitted"][-1]["labels"][0]["target_additional_gain"] += 1
    save(path, manifest)
    with pytest.raises(ValueError, match="sealed analysis|frozen source"):
        initialize(campaign)


def test_marker_source_mismatch_is_unadmitted(campaign):
    plan, freeze, _ = initialize(campaign)
    directory, marker = seed_prefix(campaign, plan["cases"][0],
        trace_rows([(100, 5), (2700, 4), (3500, 3), (3600, 2)]))
    marker["source_sha256"] = "other-source"
    save(directory / "scored-start.json", marker)
    with pytest.raises(ValueError, match="lifecycle"):
        collect(campaign, plan["cases"][0], freeze, {})
    assert not (campaign / "analysis-results/predictions/O1-3600.json").exists()


def test_late_prediction_retains_retrospective_timing(campaign):
    plan, freeze, _ = initialize(campaign)
    directory, marker = seed_prefix(campaign, plan["cases"][0],
        trace_rows([(100, 5), (2700, 4), (3500, 3), (3600, 2), (14400, -1)]))
    terminal(directory, marker)
    result = run(campaign)
    receipt = json.loads((campaign / "analysis-results/predictions/O1-3600.json").read_text())
    assert receipt["before_terminal_validation"] is False
    assert receipt["prediction_mode"] == "prespecified_retrospective"
    row = result["prospective_rows"][0]
    assert row["calculated_before_terminal_validation"] is False
    assert row["prediction_mode"] == "prespecified_retrospective"


def test_isolated_absolute_cli_finishes_missing_science(campaign):
    script = Path(__file__).parents[1] / "native_refine_overnight/analysis.py"
    completed = subprocess.run([sys.executable, "-I", "-B", str(script), "--root", str(campaign)],
        cwd=campaign, capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    assert json.loads(completed.stdout)["prospective_gaps"] == 9
    output = campaign / "analysis-results"
    assert json.loads((output / "reproduction.json").read_text())["cuda_visible_devices"] == ""
    assert not any(s["cohort"] == "prospective_N" for s in json.loads((output / "calibration.json").read_text())["metrics"])
    for name in ("forecast-gain.svg", "missed-gain.svg"):
        assert ET.parse(output / name).getroot().tag.endswith("svg")

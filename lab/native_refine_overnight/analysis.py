"""Independent CPU-only forecasting lane; consumes local durable N receipts."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import time
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "lab.native_refine_overnight"

from lab.campaigns.durable_json import write_json_durable
from .analysis_data import (CUTOFFS, HORIZON, cutoff_mean, flatten, metrics, predict,
                            retrospective, timely_minimum, verify_prefix_invariance)
from .analysis_plots import plots, write_text
from .deployment import verify_source


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def execution_snapshot(directory):
    path = directory / "result.json"
    result = read(path) if path.exists() else {}
    return dict(status=result.get("execution", {}).get("status", "not_present"),
        endpoint_present=result.get("endpoint") is not None,
        returned_at_scored_seconds=result.get("returned_at_scored_seconds"),
        result_mtime=None if not path.exists() else datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat())


def initialize(root):
    output = root / "analysis-results"
    output.mkdir(parents=True, exist_ok=True)
    source = verify_source(root)
    required = {"analysis/cohort-manifest.json"}
    required.update(f"repo/lab/native_refine_overnight/{name}.py"
                    for name in ("analysis", "analysis_data", "analysis_plots"))
    if not required <= source["files"].keys():
        raise ValueError("analysis inputs/modules are not source-bound")
    plan_path, cohort_path = root / "plan.json", root / "analysis/cohort-manifest.json"
    plan, cohort = read(plan_path), read(cohort_path)
    rows = flatten(cohort)
    native = [r for r in cohort["admitted"] if r["cohort"] == "current_N"]
    package = plan["comparison"]["reference_zip_sha256"]
    if (any(r["package_sha256"] != package for r in native)
            or len({r["fork_sha256"] for r in native}) != 1
            or plan["comparison"]["budget_seconds"] != HORIZON):
        raise ValueError("current-N package/fork/horizon differs from frozen cohort")
    if len(plan["cases"]) != 3 or len({c["case"] for c in plan["cases"]}) != 3:
        raise ValueError("expected three distinct prospective cases")
    inputs = {str(p.relative_to(root)): sha(p) for p in (plan_path, cohort_path)}
    constants = {str(t): cutoff_mean(rows, "current_N", t) for t in CUTOFFS}
    source_files = [Path(__file__), Path(__file__).with_name("analysis_data.py"),
                    Path(__file__).with_name("analysis_plots.py")]
    contract = dict(inputs=inputs, current_N_cutoff_means=constants,
        campaign_source_sha256=source["source_sha256"],
        package_sha256=package, algorithm_fork_sha256=native[0]["fork_sha256"],
        source_sha256={p.name: sha(p) for p in source_files},
        rules={"zero": "0", "recent_rate": "max(0,prior900s_gain)*(14400-t)/900",
               "cohort_mean": "mean of existing current-N within-base means at cutoff"})
    freeze_path = output / "rule-freeze.json"
    if freeze_path.exists():
        freeze = read(freeze_path)
        if any(freeze[key] != value for key, value in contract.items()):
            raise ValueError("sealed analysis inputs/rules/source changed")
    else:
        executions = {c["case"]: execution_snapshot(root / "results" / f"{c['case']}-N")
                      for c in plan["cases"]}
        freeze = dict(contract, created_at=timestamp(),
            initial_execution_states=executions,
            before_new_outcomes=not any(e["endpoint_present"] or e["status"] == "returned" for e in executions.values()),
            before_new_terminal_validations=not any((root / "results" / f"{c['case']}-N/validation.json").exists() for c in plan["cases"]),
            scope="Three fixed rules; no model fitting, controller or intervention inference")
        write_json_durable(freeze_path, freeze)
    existing = retrospective(rows)
    write_json_durable(output / "retrospective.json", dict(rows=existing, metrics=metrics(existing)))
    return plan, freeze, existing


def check_marker(directory, case, freeze):
    marker = read(directory / "scored-start.json")
    assignment = marker["assignment"]
    expected = dict(arm=f"{case['case']}-N", method="N", base_hash=case["base_hash"],
        topology_seed=case["topology_seed"], optimizer_seed=case["optimizer_seed"],
        package_sha256=freeze["package_sha256"], budget_seconds=HORIZON, stop_seconds=HORIZON)
    if any(assignment[key] != value for key, value in expected.items()):
        raise ValueError("prospective assignment differs")
    if (marker["entry_eval_count"] != 0 or marker["budget_seconds"] != HORIZON
            or marker["package_sha256"] != freeze["package_sha256"]
            or marker["source_sha256"] != freeze["campaign_source_sha256"]
            or marker["runtime_sha256"] != sha(directory / "runtime.json")):
        raise ValueError("prospective scored-start lifecycle differs")
    return marker


def collect(root, case, freeze, cache):
    directory = root / "results" / f"{case['case']}-N"
    state = dict(case=case["case"], status="pending", detail="N trace/scored-start not present")
    if not (directory / "trace.json").exists() or not (directory / "scored-start.json").exists():
        return state
    marker = check_marker(directory, case, freeze)
    trace_path = directory / "trace.json"
    stat = trace_path.stat()
    identity = (stat.st_mtime_ns, stat.st_size)
    if cache.get("identity") != identity:
        raw = trace_path.read_bytes()
        cache.update(identity=identity, trace=json.loads(raw)["trace"],
                     trace_sha256=hashlib.sha256(raw).hexdigest())
    trace = cache["trace"]
    maximum = max((row["seconds"] for row in trace), default=0)
    for cutoff in CUTOFFS:
        if maximum < cutoff:
            continue
        features = verify_prefix_invariance(trace, cutoff)
        prefix = [r for r in trace if r["seconds"] <= cutoff]
        prefix_hash = hashlib.sha256(json.dumps(prefix, sort_keys=True).encode()).hexdigest()
        prediction_path = root / "analysis-results/predictions" / f"{case['case']}-{cutoff}.json"
        if prediction_path.exists():
            old = read(prediction_path)
            if old["prefix_sha256"] != prefix_hash or old["features"] != features:
                raise ValueError("previously sealed prediction prefix changed")
            continue
        execution = execution_snapshot(directory)
        receipt = dict(case=case["case"], group=case["base_hash"], cutoff_seconds=cutoff,
            created_at=timestamp(), features=features,
            predictions=predict(features, cutoff, freeze["current_N_cutoff_means"][str(cutoff)]),
            status="forecastable" if features is not None else "unforecastable",
            raw_trace_sha256=cache["trace_sha256"], prefix_sha256=prefix_hash,
            source_sha256=marker["source_sha256"], package_sha256=freeze["package_sha256"],
            before_terminal_validation=not (directory / "validation.json").exists(),
            execution_at_prediction=execution,
            prediction_mode="live_prefix" if not execution["endpoint_present"] and execution["status"] != "returned"
                else "prespecified_retrospective",
            rule_freeze_sha256=sha(root / "analysis-results/rule-freeze.json"),
            prefix_invariance_verified=True, terminal_validation_required=True)
        write_json_durable(prediction_path, receipt)
    state.update(detail="awaiting source-bound terminal validation", last_scored_seconds=maximum)
    if not (directory / "validation.json").exists():
        return state
    validation, result = read(directory / "validation.json"), read(directory / "result.json")
    if (validation["status"] != "validated" or validation["arm"] != f"{case['case']}-N"
            or validation["method"] != "N" or validation["zip_sha256"] != freeze["package_sha256"]
            or validation["source_sha256"] != marker["source_sha256"]
            or result["source_sha256"] != marker["source_sha256"]
            or result["assignment"] != marker["assignment"]
            or result["execution"]["status"] != "returned"
            or result["returned_at_scored_seconds"] < HORIZON
            or result["policy"]["algorithm_fork"]["fork_sha256"] != freeze["algorithm_fork_sha256"]
            or result["endpoint"] != validation["endpoint"]):
        raise ValueError("terminal N validation/source/package/horizon differs")
    evidence = read(directory / "evidence.json")["files"]
    for name in ("trace.json", "result.json", "runtime.json", "scored-start.json"):
        if sha(directory / name) != evidence[name]:
            raise ValueError("terminal evidence hash differs: " + name)
    endpoint = timely_minimum(trace)
    if endpoint is None or endpoint != result["endpoint"]["best_feasible_loss"]:
        raise ValueError("strict timely endpoint reconstruction differs")
    state.update(status="validated", detail="complete N source-bound endpoint", endpoint=endpoint,
        validation_mtime=datetime.fromtimestamp((directory / "validation.json").stat().st_mtime, timezone.utc).isoformat(),
        validation_sha256=sha(directory / "validation.json"), trace_sha256=cache["trace_sha256"])
    return state


def prospective_rows(root, plan, states):
    rows = []
    for case in plan["cases"]:
        state = states[case["case"]]
        for cutoff in CUTOFFS:
            path = root / "analysis-results/predictions" / f"{case['case']}-{cutoff}.json"
            prediction = read(path) if path.exists() else None
            features = None if prediction is None else prediction["features"]
            ready = state["status"] == "validated" and features is not None
            rows.append(dict(cohort="prospective_N", group=case["base_hash"], run=f"{case['case']}-N",
                cutoff_seconds=cutoff, features=features,
                predictions=None if prediction is None else prediction["predictions"],
                target=features["best_feasible_loss"] - state["endpoint"] if ready else None,
                status="evaluated" if ready else "missing",
                detail=state["detail"] if features is not None else state["detail"] + "; no forecastable cutoff prefix",
                prediction_receipt=str(path.relative_to(root)) if prediction else None,
                prediction_mode=None if prediction is None else prediction["prediction_mode"],
                created_at=None if prediction is None else prediction["created_at"],
                calculated_before_terminal_validation=None if not ready else
                    datetime.fromisoformat(prediction["created_at"]) < datetime.fromisoformat(state["validation_mtime"])))
    return rows


def finish(root, plan, freeze, existing, states):
    output = root / "analysis-results"
    prospective = prospective_rows(root, plan, states)
    rows, summaries = existing + prospective, metrics(existing + prospective)
    gaps = [r for r in prospective if r["status"] != "evaluated"]
    result = dict(status="complete" if not gaps else "complete_with_prospective_gaps",
        finalized_at=timestamp(), states=states, prospective_gaps=gaps, metrics=summaries,
        prospective_rows=prospective, freeze_sha256=sha(output / "rule-freeze.json"),
        historical_and_current_N_separate=True, no_model_or_controller=True,
        rule_freeze_before_new_endpoints=freeze["before_new_outcomes"])
    write_json_durable(output / "calibration.json", result)
    stream = io.StringIO()
    columns = ("cohort", "group", "run", "cutoff_seconds", "status", "target",
               "zero", "recent_rate", "cohort_mean", "best_feasible_loss", "improvement_previous_900s")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    for row in rows:
        item = {key: row.get(key) for key in columns[:6]}
        item.update({key: (row.get("predictions") or {}).get(key) for key in columns[6:9]})
        item.update({key: (row.get("features") or {}).get(key) for key in columns[9:]})
        writer.writerow(item)
    write_text(output / "forecast-rows.csv", stream.getvalue())
    plots(output, rows, summaries)
    report = ["# Fixed-policy forecasting results", "", f"Finalized {result['finalized_at']}.",
        "Frozen existing data: six historical bases and five current-N runs on three bases; cohorts stay separate.",
        f"Prospective rows evaluated: {9 - len(gaps)}/9; missing: {len(gaps)}/9.",
        f"Rule freeze preceded new outcomes: {freeze['before_new_outcomes']}.",
        "No learned model, controller, GPU use or unchosen intervention values.", "",
        "| Cohort | Cutoff h | Rule | Bases | MAE | RMSE | Bias |", "|---|---:|---|---:|---:|---:|---:|"]
    for s in summaries:
        report.append(f"| {s['cohort']} | {s['cutoff_seconds']/3600:g} | {s['rule']} | {s['topology_groups']} | {s['mae']:.6g} | {s['rmse']:.6g} | {s['bias']:.6g} |")
    report += ["", "Errors average repeats within base, then weight bases equally. Bias is prediction minus truth.",
        "Retrospective cohort means leave the entire evaluated base out; prospective means remain frozen.",
        "Threshold diagnostics include false-negative/positive denominators, plateau misses and missed gain in calibration.json.",
        "Plots: forecast-gain.svg and missed-gain.svg. Full per-row results: forecast-rows.csv.",
        "Prediction receipts record whether their calculation preceded endpoint availability; late receipts are retrospective calculations of prespecified rules.",
        "", "## Prospective gaps", ""]
    report += [f"- {r['run']} at {r['cutoff_seconds']/3600:g}h: {r['detail']}" for r in gaps] or ["None."]
    report += ["", "These small, selected cohorts do not establish hidden-case generalization, confidence coverage or restart value.",
        "Reproduce with `python -B -m lab.native_refine_overnight.analysis --root <campaign>` using its frozen inputs and receipts."]
    write_text(output / "lane3-results.md", "\n".join(report) + "\n")
    write_json_durable(output / "reproduction.json", dict(freeze=freeze,
        artifacts={p.name: sha(p) for p in output.iterdir()
                   if p.is_file() and p.name not in ("reproduction.json", "complete.json")},
        cpu_only=True, cuda_visible_devices=os.environ.get("CUDA_VISIBLE_DEVICES"),
        command="python -B -m lab.native_refine_overnight.analysis --root <campaign>"))
    write_json_durable(output / "complete.json", dict(status=result["status"],
        finalized_at=result["finalized_at"], prospective_gaps=len(gaps),
        reproduction_sha256=sha(output / "reproduction.json")))
    return result


def run(root):
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    root = Path(root).resolve()
    plan, freeze, existing = initialize(root)
    deadline = datetime.fromisoformat(plan["deadline"])
    if deadline.tzinfo is None:
        raise ValueError("analysis deadline must include timezone")
    seal_at = datetime.fromisoformat(plan["analysis"]["finalize_at"])
    if seal_at.tzinfo is None or seal_at > deadline:
        raise ValueError("analysis finalization must be timezone-aware and within deadline")
    caches = {c["case"]: {} for c in plan["cases"]}
    while True:
        states = {}
        for case in plan["cases"]:
            try:
                states[case["case"]] = collect(root, case, freeze, caches[case["case"]])
            except (OSError, ValueError, KeyError, TypeError) as error:
                states[case["case"]] = dict(case=case["case"], status="unadmitted",
                                           detail=f"{type(error).__name__}: {error}")
        write_json_durable(root / "analysis-results/status.json", dict(updated_at=timestamp(),
            seal_at=seal_at.isoformat(), states=states, independent_of_ssh=True))
        if all(s["status"] == "validated" for s in states.values()) or datetime.now(timezone.utc) >= seal_at:
            return finish(root, plan, freeze, existing, states)
        time.sleep(30)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    result = run(parser.parse_args().root)
    print(json.dumps(dict(status=result["status"], prospective_gaps=len(result["prospective_gaps"]))))


if __name__ == "__main__":
    main()

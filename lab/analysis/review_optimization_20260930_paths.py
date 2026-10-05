"""Retained state/horizon contrasts and exact Round 3 paired prefix diagnostics."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import tarfile
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "run_data/review-20260930/optimization"
ROUND3 = (
    ROOT / "run_data/round3-preparation-20260929/campaign-galvani-independent/results",
    ROOT / "run_data/round3-preparation-20260929/campaign-galvani-fourth-device-fix/results",
    ROOT / "run_data/round3-repeat-20260930/retained/validated-root/results")


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def curve(trace):
    times, values = [], []
    best, previous = math.inf, -1.0
    for row in trace:
        time = row["seconds"]
        assert math.isfinite(time) and time >= previous
        previous = time
        assert len(row["losses"]) == len(row["feasible"])
        if time > 14400:
            continue
        for value, feasible in zip(row["losses"], row["feasible"], strict=True):
            if feasible is True and value is not None and math.isfinite(float(value)):
                best = min(best, float(value))
        if math.isfinite(best):
            times.append(time)
            values.append(best)
    assert times and values
    return np.array(times), np.array(values)


def value_at(times, values, cutoff):
    index = np.searchsorted(times, cutoff, side="right") - 1
    assert index >= 0
    return float(values[index])


def round3_audit():
    pairs, curves = {}, {}
    cutoffs = (300, 900, 3600, 7200, 10800, 14340, 14370, 14385, 14400)
    for directory in ROUND3:
        for case in ("F1", "F2", "F3", "F1repeat", "F3repeat"):
            paths = [directory / f"{case}-{m}" for m in ("N", "R")]
            if not all((p / "result.json").exists() for p in paths):
                continue
            result = [read(p / "result.json") for p in paths]
            assert result[0]["assignment"]["topology_seed"] == result[1]["assignment"]["topology_seed"]
            assert result[0]["assignment"]["optimizer_seed"] == result[1]["assignment"]["optimizer_seed"]
            assert result[0]["assignment"]["base_hash"] == result[1]["assignment"]["base_hash"]
            traces = []
            for method, path, record in zip(("N", "R"), paths, result, strict=True):
                evidence = read(path / "evidence.json")["files"]
                for name in ("trace.json", "result.json", "runtime.json", "scored-start.json"):
                    assert sha(path / name) == evidence[name]
                trace = read(path / "trace.json")["trace"]
                t, y = curve(trace)
                assert y[-1] == record["endpoint"]["best_feasible_loss"]
                assert sum(len(row["losses"]) for row in trace[:128]) == 1024
                traces.append(trace)
                curves[(case, method)] = (t, y)
            screen = [np.array([v for row in trace[:128] for v in row["losses"]]) for trace in traces]
            flags = [np.array([v for row in trace[:128] for v in row["feasible"]]) for trace in traces]
            assert np.array_equal(*flags)
            difference = np.abs(screen[0] - screen[1])
            prefix = {}
            for cutoff in cutoffs:
                values = {m: value_at(*curves[(case, m)], cutoff) for m in ("N", "R")}
                prefix[str(cutoff)] = dict(values, N_minus_R=values["N"] - values["R"])
            refinement_rows = traces[1][128:320]
            assert sum(len(row["losses"]) for row in refinement_rows) == 1536
            refinement_end = refinement_rows[-1]["seconds"]
            refinement_values = {m: value_at(*curves[(case, m)], refinement_end) for m in ("N", "R")}
            admitted_minima = {}
            for method, trace, offset in (("N", traces[0], 128), ("R", traces[1], 320)):
                first_main = trace[offset:offset + 2]
                assert sum(len(row["losses"]) for row in first_main) == 16
                admitted_minima[method] = min(v for row in first_main
                    for v, f in zip(row["losses"], row["feasible"], strict=True)
                    if f and v is not None and math.isfinite(v))
            pairs[case] = dict(topology_seed=result[0]["assignment"]["topology_seed"],
                optimizer_seed=result[0]["assignment"]["optimizer_seed"],
                base_hash=result[0]["assignment"]["base_hash"],
                screen=dict(points=1024, exactly_equal_flags=True,
                    differing_losses=int((difference != 0).sum()),
                    maximum_absolute_loss_difference=float(difference.max()),
                    best_feasible=[float(v[f].min()) for v, f in zip(screen, flags, strict=True)]),
                methods={m: dict(path=str(p.relative_to(ROOT)), trace_sha256=sha(p / "trace.json"),
                    source_sha256=r["source_sha256"], package_sha256=r["assignment"]["package_sha256"],
                    algorithm_fork=r["policy"]["algorithm_fork"]["fork_sha256"],
                    endpoint=r["endpoint"], refinement=r["policy"]["refinement"])
                    for m, p, r in zip(("N", "R"), paths, result, strict=True)},
                prefix=prefix, admitted_first_main_minimum=admitted_minima,
                equal_elapsed_refinement_end=dict(seconds=refinement_end,
                    **refinement_values, N_minus_R=refinement_values["N"] - refinement_values["R"]))
            mixed_path = directory / f"{case}-S"
            if (mixed_path / "result.json").exists():
                mixed_record = read(mixed_path / "result.json")
                mixed_evidence = read(mixed_path / "evidence.json")["files"]
                for name in ("trace.json", "result.json", "runtime.json", "scored-start.json"):
                    assert sha(mixed_path / name) == mixed_evidence[name]
                assert mixed_record["assignment"]["base_hash"] == pairs[case]["base_hash"]
                assert mixed_record["assignment"]["optimizer_seed"] == pairs[case]["optimizer_seed"]
                mixed_trace = read(mixed_path / "trace.json")["trace"]
                mixed_times, mixed_values = curve(mixed_trace)
                assert mixed_values[-1] == mixed_record["endpoint"]["best_feasible_loss"]
                assert [r["losses"] for r in mixed_trace[:128]] == [r["losses"] for r in traces[1][:128]]
                assert [r["feasible"] for r in mixed_trace[:128]] == [r["feasible"] for r in traces[1][:128]]
                pairs[case]["mixed_clock_S_control"] = dict(path=str(mixed_path.relative_to(ROOT)),
                    trace_sha256=sha(mixed_path / "trace.json"), endpoint=float(mixed_values[-1]),
                    source_sha256=mixed_record["source_sha256"],
                    R_minus_S=float(curves[(case, "R")][1][-1] - mixed_values[-1]),
                    first_1024_loss_and_feasibility_arrays_identical=True)
    assert len(pairs) == 5
    assert sum("mixed_clock_S_control" in p for p in pairs.values()) == 2
    return pairs, curves


def old_minimum(record, cutoff):
    initial = record.get("fork_best_feasible_loss")
    candidates = [] if initial is None else [initial]
    candidates.extend(row["loss"] for row in record["trace"]
                      if row["elapsed_seconds"] <= cutoff and row["feasible"]
                      and math.isfinite(row["loss"]))
    return min(candidates) if candidates else None


def old_audit():
    records = []
    for exp, directory in ((79, "exp079_dynamic_action_response"), (80, "exp080_state_retention_interaction")):
        for path in sorted((ROOT / "run_data" / directory / "results").glob("topology*/optimizer*/*.json")):
            record = read(path)
            if "trace" not in record:
                continue
            all_minimum = old_minimum(record, math.inf)
            if all_minimum is None:
                assert record["best_feasible_loss"] is None
            else:
                assert abs(all_minimum - record["best_feasible_loss"]) <= 1e-12
            cutoffs = (90,) if exp == 79 else (90, 240)
            records.append(dict(experiment=exp, topology=record["topology_seed"],
                action=record.get("action", record.get("start_name")),
                state=record.get("state_mode", "reset"),
                source=record["campaign_source_fingerprint"], runtime=record["runtime_fingerprint"],
                fork_state=record["fork_state_fingerprint"], base_hash=record["base_hash"],
                path=str(path.relative_to(ROOT)), sha256=sha(path),
                historical_complete_minimum=all_minimum,
                timely_minimum={str(t): old_minimum(record, t) for t in cutoffs},
                late_rows=sum(row["elapsed_seconds"] > record["budget_seconds"] for row in record["trace"])))
    assert sum(r["experiment"] == 79 for r in records) == 25
    assert sum(r["experiment"] == 80 for r in records) == 8
    return records


def forecast_audit():
    path = ROOT / "docs/research/2026-09-07-meta-continuation-data.json"
    dataset = read(path)
    checked, sources, common_modules = 0, [], None
    for source in dataset["sources"]:
        raw_path, validation_path = [ROOT / source[key] for key in ("raw_file", "validation_file")]
        assert sha(raw_path) == source["raw_sha256"]
        assert sha(validation_path) == source["validation_sha256"]
        record, validation = read(raw_path), read(validation_path)
        assert record["identity"]["base_hash"] == source["base_hash"]
        assert record["source"] == source["source"] and record["topology"] == source["topology"]
        times, values = curve(record["trace"])
        endpoint = value_at(times, values, 14400)
        assert endpoint == validation["loss"]
        for row in dataset["rows"]:
            if row["topology"] != source["topology"]:
                continue
            cutoff = row["cutoff_seconds"]
            window = [e for e in record["trace"] if cutoff - 900 < e["seconds"] <= cutoff]
            count = sum(len(e["losses"]) for e in window)
            current = value_at(times, values, cutoff)
            features = dict(remaining_fraction=(14400 - cutoff) / 14400,
                best_feasible_loss=current,
                improvement_previous_900s=value_at(times, values, cutoff - 900) - current,
                feasible_fraction_previous_900s=sum(sum(e["feasible"]) for e in window) / count,
                evaluations_per_second_previous_900s=count / 900)
            targets = dict(best_feasible_loss_at_14400s=endpoint,
                           additional_gain_until_14400s=current - endpoint)
            assert features == row["features"] and targets == row["targets"]
            checked += 1
        bundle_root = raw_path.parents[2]
        manifest = read(bundle_root / "source-manifest.json")
        module_names = ("run_data/exp092/reference/rank4_compatible.py",
                        "run_data/exp092/reference/rank4.py",
                        "lab/public_reference/worker.py", "lab/public_reference/phases.py")
        with tarfile.open(bundle_root / "source.tar.gz") as archive:
            modules = {name: hashlib.sha256(archive.extractfile(name).read()).hexdigest()
                       for name in module_names}
        assert all(manifest[name] == digest for name, digest in modules.items())
        if common_modules is None:
            common_modules = modules
        assert modules == common_modules
        sources.append(dict(source, endpoint=endpoint,
                            source_manifest_sha256=sha(bundle_root / "source-manifest.json")))
    assert checked == 15 and len(sources) == 5
    payload = dict(scope="Unchanged-policy forecasting labels; no unchosen intervention identified or model trained.",
        input=str(path.relative_to(ROOT)), input_sha256=sha(path), rows_exactly_rederived=checked,
        topology_groups=len(sources), identical_executed_modules=common_modules, sources=sources)
    (OUTPUT / "fixed-policy-forecast-audit.json").write_text(json.dumps(payload, indent=2) + "\n")


def plot(pairs, curves):
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), constrained_layout=True)
    grid = np.arange(900, 14401, 30)
    for case, ax in zip(pairs, axes.flat, strict=False):
        delta = [value_at(*curves[(case, "N")], t) - value_at(*curves[(case, "R")], t) for t in grid]
        ax.step(grid / 60, delta, where="post", color="#1d5d78", linewidth=1.7)
        ax.axhline(0, color="#a14628", linestyle="--", linewidth=1)
        ax.scatter([240], [delta[-1]], color="#1d5d78", s=24)
        ax.set(title=f"{case} · optimizer seed {pairs[case]['optimizer_seed']}",
               xlabel="Scored minutes", ylabel="N minus R · signed feasible loss", xlim=(15, 240))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=.15)
    axes.flat[-1].axis("off")
    axes.flat[-1].text(.02, .8, "Below zero: N leads\nAbove zero: R leads\n\nEvery curve uses timely logged\nphysical feasibility and exact minima.\n\nEach facet has its own loss scale.\nFive paired seeds; three topologies.",
                       transform=axes.flat[-1].transAxes, va="top", fontsize=11)
    fig.suptitle("Round 3: controlled screens, ranking reversals and variable endpoint margins", fontsize=13)
    fig.savefig(OUTPUT / "round3-paired-prefix.png", dpi=180)
    fig.savefig(OUTPUT / "round3-paired-prefix.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    pairs, curves = round3_audit()
    old = old_audit()
    source_zip = ROOT / "run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip"
    with zipfile.ZipFile(source_zip) as archive:
        source = archive.read("assets/rank4_compatible.py").decode()
        assert "if resume_state is None and self.screen_pool > B:" in source
        assert "m = jnp.zeros_like(X)" in source and "v = jnp.zeros_like(X)" in source
        assert '"n_chains": 16' in source
    payload = dict(round3_pairs=pairs, historical_79_80=old,
        source_zip_sha256=sha(source_zip),
        limitations=["N/R change refinement, selected starts, correction clocks and charged time together.",
            "Initial pool equality does not establish equality of admitted continuation states.",
            "Round3 sources/runtime receipts are retained; no H100 execution was performed.",
            "EXP079 has five action candidates, EXP080 only two; full winner comparisons require common sets.",
            "Historical protocol minima and strict timely minima are separately retained."])
    (OUTPUT / "state-horizon-audit.json").write_text(json.dumps(payload, indent=2) + "\n")
    forecast_audit()
    plot(pairs, curves)
    print(json.dumps(dict(round3_pairs=len(pairs), historical_rows=len(old),
                          exact_endpoint_reconstruction=True), indent=2))


if __name__ == "__main__":
    main()

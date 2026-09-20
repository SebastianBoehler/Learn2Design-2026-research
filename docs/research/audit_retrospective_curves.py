"""Recheck six retained pairs and their finite-horizon rankings, without evaluation."""
import importlib.util
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "retained_audit", Path(__file__).parent / "2026-09-07-six-perspectives/audit_local_evidence.py"
)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
PAIRS = [
    ("exp098", 377, "heartbeat-20260908-1954", "rank4_current_selection"),
    ("exp098", 379, "heartbeat-20260908-1953", "rank4_current_selection"),
    ("exp101", 377, "capture-20260909-0451", "rank4_logit_diversity"),
    ("exp101", 379, "capture-20260909-0451", "rank4_logit_diversity"),
    ("exp105", 383, "capture-20260909-1739-terminal", "rank4_logit_diversity"),
    ("exp105", 384, "capture-20260909-1739-terminal", "rank4_logit_diversity"),
]


def incumbent(trace, cutoff):
    return min(
        loss for event in trace if event["seconds"] <= cutoff
        for loss, feasible in zip(event["losses"], event["feasible"])
        if feasible and loss is not None and math.isfinite(loss)
    )


def audit_arm(captured, method, hashes, validator, deployment):
    paths = [f"science/raw/{method}{suffix}" for suffix in
             ("-result.json", "-result.probe.json", "-validation.json")]
    for path in paths:
        assert AUDIT.sha((captured / path).read_bytes()) == hashes[path], path
    row, probe, expected = [AUDIT.read(captured / path) for path in paths]
    observed = validator(row, probe, deployment["source"])
    assert observed == expected, "own-source validation mismatch"
    checkpoints = {str(s): incumbent(row["trace"], s) for s in (3600, 7200, 10800, 14400)}
    assert checkpoints["14400"] == observed["loss"]
    return dict(raw=str((captured / paths[0]).relative_to(ROOT)), raw_sha256=hashes[paths[0]],
                source=row["source"], source_archive_sha256=deployment["archive_sha256"],
                checkpoints=checkpoints, evaluations=row["eval_count"],
                base_hash=row["identity"]["base_hash"],
                selection_events=[s for s in row["phase_log"] if s.startswith("select@")],
                own_archive_validation=True)


def main():
    results = []
    for experiment, topology, capture, candidate in PAIRS:
        deployment = AUDIT.read(ROOT / f"run_data/{experiment}/latest-{topology}.json")
        local = Path(deployment["local_root"])
        validator = AUDIT.frozen_validator(local, deployment)
        captured = local / capture
        hashes_path = captured / "hashes.json"
        if experiment == "exp098":
            hashes_path = local / f"{capture}-hashes.json"
        hashes = AUDIT.read(hashes_path)
        arms = {}
        for method in ("rank4", candidate):
            arms[method] = audit_arm(captured, method, hashes, validator, deployment)
        deltas = {
            hour: arms[candidate]["checkpoints"][hour] - arms["rank4"]["checkpoints"][hour]
            for hour in ("3600", "7200", "10800", "14400")
        }
        traces = {
            method: AUDIT.read(captured / f"science/raw/{method}-result.json")["trace"]
            for method in arms
        }
        # Sampling defines brackets only, not an exact crossing timestamp.
        minute_winners = [
            (second, incumbent(traces[candidate], second) < incumbent(traces["rank4"], second))
            for second in range(3600, 14401, 60)
        ]
        switches = [
            [previous[0], current[0]]
            for previous, current in zip(minute_winners, minute_winners[1:])
            if previous[1] != current[1]
        ]
        results.append(dict(experiment=experiment, topology=topology, arms=arms,
                            candidate_minus_native=deltas, winner_switch_brackets_seconds=switches))
    output = ROOT / "docs/research/2026-09-09-retrospective-curves.json"
    output.write_text(json.dumps(dict(
        scope="Six selected contemporary development pairs, twelve own-archive validated rows; no simulator rerun",
        pairs=results,
    ), indent=2) + "\n")
    for row in results:
        print(row["experiment"], row["topology"], row["candidate_minus_native"],
              row["winner_switch_brackets_seconds"])


if __name__ == "__main__":
    main()

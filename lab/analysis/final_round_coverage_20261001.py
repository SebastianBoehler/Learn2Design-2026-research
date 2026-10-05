"""Recheck retained evidence and inventory coverage without Objective execution."""
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from review_20260930_common import reconstruct

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "run_data/final-round-groundwork-20261001"
FINAL = ROOT / ("run_data/overnight-20260930/campaign-galvani-corrected/"
                "retained/20261001T053955.470099Z")


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(name, value):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def retained_snapshot():
    before, after = (read(FINAL / f"remote-{suffix}.json") for suffix in ("before", "after"))
    rows = lambda record: {row["path"]: (row["bytes"], row["sha256"]) for row in record["rows"]}
    assert rows(before) == rows(after)
    for path, (size, digest) in rows(after).items():
        local = FINAL / path
        assert local.stat().st_size == size and sha(local) == digest, path
    source = read(FINAL / "source-manifest.json")
    for path, digest in source["files"].items():
        assert sha(FINAL / path) == digest, path
    receipt = read(FINAL / "retention-receipt.json")
    assert receipt["status"] == "closed" and receipt["source_sha256"] == source["source_sha256"]
    return dict(files=len(after["rows"]), bytes=sum(row["bytes"] for row in after["rows"]),
                source_files=len(source["files"]), source_sha256=source["source_sha256"],
                stable_retained_inventory=True, live_remote_inspection=False)


def histories():
    old_path = ROOT / "run_data/review-20260930/coverage.json"
    old = read(old_path)
    records = []
    for row in old["full_local_runs"]:
        raw = ROOT / row["raw"]
        assert sha(raw) == row["raw_sha256"], row["raw"]
        result = reconstruct(raw)
        assert result["endpoint"] == row["endpoint"], row["raw"]
        records.append(dict(row, reconstruction="October 1 raw hash and feasible endpoint",
                            best_seconds=result["best_seconds"]))
    for directory in sorted((FINAL / "results").glob("O*-*")):
        evidence = read(directory / "evidence.json")
        for path, digest in evidence["files"].items():
            assert sha(directory / path) == digest
        result = read(directory / "result.json")
        assignment = result["assignment"]
        raw = directory / "trace.json"
        endpoint = reconstruct(raw)
        assert endpoint["endpoint"] == result["endpoint"]["score"]
        start = read(directory / "scored-start.json")
        assert start["entry_eval_count"] == 0 and start["assignment"] == assignment
        validation = read(directory / "validation.json")
        assert validation["status"] == "validated"
        assert validation["endpoint"] == result["endpoint"]
        assert result["execution"]["status"] == "returned"
        records.append(dict(raw=str(raw.relative_to(ROOT)), raw_sha256=sha(raw),
            endpoint=endpoint["endpoint"], best_seconds=endpoint["best_seconds"],
            base_hash=assignment["base_hash"], topology_seed=assignment["topology_seed"],
            optimizer_seed=assignment["optimizer_seed"], method=assignment["method"],
            source_sha256=start["source_sha256"], package_sha256=start["package_sha256"],
            horizon_seconds=assignment["budget_seconds"], finalized=True,
            ledger=str((directory / "validation.json").relative_to(ROOT)),
            reconstruction="October 1 raw/evidence/start/endpoint/validation"))
    assert len(records) == 156
    assert len({row["raw_sha256"] for row in records}) == len(records)
    save("coverage.json", dict(records=records, prior_ledger_sha256=sha(old_path),
        counts=dict(complete_local_histories=len(records),
                    distinct_recorded_bases=len({row["base_hash"] for row in records}),
                    finalized_records=sum(row["finalized"] for row in records),
                    new_four_hour_histories=6, new_recorded_bases=3),
        limits=old["gaps"] + ["File inventory is not a manual scientific review of every sample.",
            "Source closures and causal claims are reviewed at the declared persona scope.",
            "Official Round 2 and donor counts remain separate from these local histories."]))
    return records


def inventory():
    files = subprocess.check_output(["rg", "--files", "--hidden", "--no-ignore", "run_data", ".weco"],
                                    cwd=ROOT, text=True).splitlines()
    groups = {}
    for path in files:
        parts = Path(path).parts
        group = "/".join(parts[:2])
        row = groups.setdefault(group, dict(files=0, suffixes=Counter(), evidence_paths=[]))
        row["files"] += 1
        row["suffixes"][Path(path).suffix or "<none>"] += 1
        if Path(path).name in {"trace.json", "curve.json", "gate_report.json", "result.json",
                                "complete-validation.json", "local-verification.json"}:
            row["evidence_paths"].append(path)
    save("inventory.json", dict(scope="all locally available ignored run_data and .weco filenames",
        groups=groups, files=files, total_files=len(files),
        caveat="Copies, checkpoints and snapshots are not independent experiments."))
    catalog = read(ROOT / "research_artifact/catalog/experiments.json")
    campaigns = read(ROOT / "research_artifact/catalog/current_campaigns.json")
    save("catalog-coverage.json", dict(historical_nodes=catalog["nodes"],
        current_campaigns=campaigns["campaigns"],
        caveat="Catalog decisions retain their dated rules and are not universal method bans."))
    return len(files), len(groups)


def main():
    snapshot = retained_snapshot()
    records = histories()
    files, roots = inventory()
    save("coverage-receipt.json", dict(snapshot=snapshot, raw_histories=len(records),
        distinct_bases=len({row["base_hash"] for row in records}), inventory_files=files,
        inventory_roots=roots, objective_evaluations=0, cloud_actions=0))
    print(json.dumps(read(OUT / "coverage-receipt.json"), indent=2))


if __name__ == "__main__":
    main()

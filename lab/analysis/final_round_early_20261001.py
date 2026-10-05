"""Verify the early archive, first A100 checks and official Round 2 locally."""
import csv
import hashlib
import json
import zipfile
from statistics import mean

from final_round_coverage_20261001 import OUT, ROOT, read, save, sha


def archive():
    root = ROOT / "research_artifact/evidence"
    manifest = read(root / "manifest.json")
    path = root / manifest["archive"]
    assert sha(path) == manifest["archive_sha256"]
    rows, checked = [], 0
    with zipfile.ZipFile(path) as bundle:
        for entry in manifest["members"]:
            data = bundle.read(entry["path"])
            assert len(data) == entry["bytes"]
            assert hashlib.sha256(data).hexdigest() == entry["sha256"]
            checked += 1
            if not entry["path"].endswith(".json"):
                continue
            value = json.loads(data)
            if not isinstance(value, dict) or "gate" not in value:
                continue
            row = dict(path=entry["path"], sha256=entry["sha256"],
                       gate=value["gate"], experiment=value.get("experiment"),
                       verification="archived gate bytes; not every underlying trajectory")
            losses = value.get("losses", {})
            baseline, candidate = value.get("baseline"), value.get("candidate")
            if baseline in losses and candidate in losses:
                left, right = losses[baseline], losses[candidate]
                if (isinstance(left, dict) and isinstance(right, dict) and left.keys() == right.keys()
                        and left and all(isinstance(v, (int, float))
                                         for v in (*left.values(), *right.values()))):
                    differences = {key: right[key] - left[key] for key in left}
                    row["independently_recomputed"] = dict(case_deltas=differences,
                        baseline_mean=mean(left.values()), candidate_mean=mean(right.values()),
                        paired_mean_delta=mean(differences.values()),
                        wins=sum(v < 0 for v in differences.values()))
            rows.append(row)
    save("early-archive.json", dict(archive_sha256=manifest["archive_sha256"],
        manifest_members_verified=checked, gate_records=rows,
        limits=["Summaries are short-horizon evidence, not four-hour histories.",
                "EXP056-062 executed-source closure remains missing.",
                "Archive source identity does not prove runtime or full-state comparability."]))
    return checked, len(rows)


def first_a100():
    records = []
    root = ROOT / ".weco/a100_first_experiments/results"
    for path in sorted(root.rglob("*.json")):
        value = read(path)
        if "best_feasible_loss" in value:
            records.append(dict(path=str(path.relative_to(ROOT)), sha256=sha(path), **value))
    pairs = []
    for directory, budget in (("validation_300s", 300), ("final_check_600s", 600)):
        selected = [r for r in records if f"/{directory}/" in r["path"]]
        seeds = sorted({r["topology_seed"] for r in selected})
        for seed in seeds:
            methods = {r["algorithm"]: r for r in selected if r["topology_seed"] == seed}
            assert set(methods) == {"adam", "weco-step30"}
            assert all(r["budget_seconds"] == budget for r in methods.values())
            pairs.append(dict(directory=directory, topology_seed=seed, budget_seconds=budget,
                candidate_minus_adam=methods["weco-step30"]["best_feasible_loss"] -
                                     methods["adam"]["best_feasible_loss"]))
    save("first-a100.json", dict(records=records, pairs=pairs,
        validation_mean_delta=mean(r["candidate_minus_adam"] for r in pairs
                                   if r["budget_seconds"] == 300),
        final_reserved_delta=next(r["candidate_minus_adam"] for r in pairs
                                  if r["budget_seconds"] == 600),
        limits=["Original JSON summaries do not retain full evaluation arrays or optimizer seeds.",
                "Do not infer four-hour failure from these 300/600-second outcomes."]))
    return len(records)


def round2():
    root = ROOT / "run_data/official_round2/53c672eca12d/competition_data/round2"
    manifest = read(root / "manifest.json")
    for row in manifest["files"]:
        path = root / row["path"]
        assert path.stat().st_size == row["bytes"] and sha(path) == row["sha256"]
    def load(name):
        with (root / name).open() as stream:
            return list(csv.DictReader(stream))
    runs, checkpoints, leaderboard = map(load, ("runs.csv", "checkpoints.csv", "leaderboard.csv"))
    cp = {(r["participant_id"], r["run_number"], r["elapsed_minutes"]): r for r in checkpoints}
    for row in runs:
        final = cp[(row["participant_id"], row["run_number"], "240")]
        assert final["is_exact"] == "True"
        assert float(final["best_feasible_loss"]) == float(row["score_loss"])
    for row in leaderboard:
        selected = [r for r in runs if r["participant_id"] == row["participant_id"]]
        assert len(selected) == 10
        assert abs(mean(float(r["score_loss"]) for r in selected) -
                   float(row["mean_feasible_loss"])) < 1e-12
    save("round2-verification.json", dict(manifest_sha256=sha(root / "manifest.json"),
        files_verified=len(manifest["files"]), endpoints=len(runs), checkpoints=len(checkpoints),
        participants=len(leaderboard), shared_topologies=10,
        limits=["Different participants share the same ten cases; 600 is not independent topology breadth.",
                "Published prefixes can be upper bounds; full competitor histories/source are absent."]))


def main():
    members, gates = archive()
    first = first_a100()
    round2()
    print(f"Verified {members} archived members, {gates} gate records, {first} first A100 rows and Round 2.")


if __name__ == "__main__":
    main()

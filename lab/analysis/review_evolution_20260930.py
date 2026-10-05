"""Read retained historical evidence and Git; never evaluate an Objective."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "run_data/review-20260930/evolution"
GIT = "/Applications/GitHub Desktop.app/Contents/Resources/app/git/bin/git"
TIMES = (3600, 7200, 10800, 14400)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text())


def summary(deltas: list[float]) -> dict:
    return {
        "n": len(deltas), "wins": sum(x < 0 for x in deltas),
        "mean_delta": statistics.mean(deltas),
        "median_delta": statistics.median(deltas),
        "worst_harm": max(deltas),
        "leave_one_out": [statistics.mean(deltas[:i] + deltas[i + 1:])
                          for i in range(len(deltas))] if len(deltas) > 1 else [],
    }


def reconstruct(path: str, expected_hash: str | None = None) -> dict:
    actual = sha(ROOT / path)
    if expected_hash:
        assert actual == expected_hash, path
    raw = load(path)
    curve = {str(t): math.inf for t in TIMES}
    first_feasible = math.inf
    best_time = None
    endpoint = math.inf
    admitted = 0
    feasible_count = 0
    for row in raw["trace"]:
        seconds = float(row["seconds"])
        losses = row.get("losses", [row.get("loss")])
        flags = row.get("feasible")
        if not isinstance(flags, list):
            flags = [flags]
        assert len(losses) == len(flags), path
        for loss, flag in zip(losses, flags):
            if seconds > 14400:
                continue
            admitted += 1
            if not flag or not math.isfinite(float(loss)):
                continue
            feasible_count += 1
            first_feasible = min(first_feasible, seconds)
            if loss < endpoint:
                endpoint, best_time = float(loss), seconds
            for t in TIMES:
                if seconds <= t:
                    curve[str(t)] = min(curve[str(t)], float(loss))
    assert math.isfinite(endpoint), path
    identity = raw.get("identity", {})
    return {
        "raw": path, "raw_sha256": actual, "endpoint": endpoint,
        "cutoffs": curve, "first_feasible_seconds": first_feasible,
        "best_seconds": best_time, "timely_evaluations": admitted,
        "timely_feasible_fraction": feasible_count / admitted,
        "eval_count": raw["eval_count"], "scored_seconds": raw["scored_seconds"],
        "topology": raw["topology"], "method": raw["method"],
        "identity": identity, "source": raw["source"],
        "runtime": raw.get("runtime"),
        "late_hour_gain": curve["10800"] - endpoint,
    }


def early_archive() -> dict:
    manifest = load("research_artifact/evidence/manifest.json")
    archive = ROOT / "research_artifact/evidence/raw_snapshot.zip"
    assert sha(archive) == manifest["archive_sha256"]
    members = {m["path"]: m for m in manifest["members"]}
    result = {"archive_sha256": manifest["archive_sha256"], "gates": {}, "exp051": []}
    with zipfile.ZipFile(archive) as bundle:
        for name in bundle.namelist():
            chosen = any(tag in name for tag in ("exp030_common_state", "exp033_common_state",
                         "exp047_archive", "exp051_submission", "exp052_reset"))
            if not chosen or not name.endswith(".json"):
                continue
            blob = bundle.read(name)
            assert hashlib.sha256(blob).hexdigest() == members[name]["sha256"]
            raw = json.loads(blob)
            if name.endswith("gate_report.json"):
                result["gates"][name] = raw
            elif "exp051_submission" in name:
                result["exp051"].append({"member": name, "sha256": members[name]["sha256"], **raw})
    assert len(result["exp051"]) == 20
    pairs = {}
    for row in result["exp051"]:
        pairs.setdefault(row["topology_seed"], {})[row["arm"]] = row
    deltas = [p["submission-archive20-archive60-adam-0.2"]["best_feasible_loss"] -
              p["plain-strict-clock-adam-0.2"]["best_feasible_loss"] for p in pairs.values()]
    result["exp051_summary"] = summary(deltas)
    result["exp051_summary"]["scope"] = "ten 1200-second topology pairs; summaries and sampled curves, not full evaluation arrays"
    result["exp051_summary"]["topology_deltas"] = dict(zip(pairs, deltas))
    return result


def reference_pairs() -> list[dict]:
    record = load("run_data/round2/six-pair-summary-20260908-0314.json")
    result = []
    for pair in record["pairs"]:
        arms = {name: reconstruct(item["raw"], item["sha256"])
                for name, item in pair["arms"].items()}
        for name, arm in arms.items():
            assert arm["endpoint"] == pair["arms"][name]["loss"]
            assert arm["identity"]["base_hash"] == pair["arms"][name]["base_hash"]
        result.append({"topology": pair["topology"], "arms": arms,
                       "delta": arms["rank4"]["endpoint"] - arms["control"]["endpoint"]})
    return result


def later_pairs(experiment: str, stamp: str) -> list[dict]:
    receipt = load(f"run_data/{experiment}/terminal-validation-{stamp}.json")
    result = []
    for item in receipt["results"]:
        capture_dir = Path(receipt["capture"]).stem
        pattern = f"**/{capture_dir}/science/raw/*-result.json"
        paths = list((ROOT / f"run_data/{experiment}").glob(pattern))
        arms = {}
        raw_records = {}
        for row in item["rows"]:
            matches = [p for p in paths if f"{item['topology']}-" in str(p)
                       and p.name == row["method"] + "-result.json"]
            assert len(matches) == 1, matches
            path = str(matches[0].relative_to(ROOT))
            arm = reconstruct(path, item["raw_hashes"][row["method"]])
            assert arm["endpoint"] == row["loss"]
            arms[row["method"]] = arm
            raw_records[row["method"]] = load(path)
        control = "rank4" if experiment == "exp109" else "control"
        paired = {"topology": item["topology"], "arms": arms,
                       "delta": arms["rank4_mixed_age"]["endpoint"] - arms[control]["endpoint"],
                       "paired_screen": item["paired_screen"]}
        if experiment == "exp109":
            first = None
            for index, (a, b) in enumerate(zip(raw_records[control]["trace"],
                                               raw_records["rank4_mixed_age"]["trace"])):
                if a["losses"] != b["losses"] or a["feasible"] != b["feasible"]:
                    first = {"trace_batch_index": index, "native_seconds": a["seconds"],
                             "mixed_seconds": b["seconds"],
                             "max_absolute_loss_difference": max(abs(l-r) for l, r in zip(a["losses"], b["losses"]))}
                    break
            paired["first_difference_by_trace_position"] = first
            paired["first_clear_events"] = {k: d["correction_age"]["events"][0]
                                            for k, d in raw_records.items()}
            paired["first_evaluation_hashes"] = {k: d["first_evaluation_sha256"]
                                                 for k, d in raw_records.items()}
        result.append(paired)
    return result


def curve_pairs() -> list[dict]:
    result = []
    for pair in load("docs/research/2026-09-09-retrospective-curves.json")["pairs"]:
        arms = {name: reconstruct(item["raw"], item["raw_sha256"])
                for name, item in pair["arms"].items()}
        candidate = next(n for n in arms if n != "rank4")
        deltas = {str(t): arms[candidate]["cutoffs"][str(t)] -
                  arms["rank4"]["cutoffs"][str(t)] for t in TIMES}
        assert deltas == pair["candidate_minus_native"]
        result.append({"experiment": pair["experiment"], "topology": pair["topology"],
                       "arms": arms, "deltas": deltas})
    return result


def git_inventory() -> dict:
    cmd = [GIT, "log", "--reverse", "--format=%H%x1f%aI%x1f%cI%x1f%an%x1f%s"]
    output = subprocess.check_output(cmd, cwd=ROOT, text=True)
    commits = [dict(zip(("sha", "authored", "committed", "author", "subject"), line.split("\x1f")))
               for line in output.splitlines()]
    own = [c for c in commits if c["author"].casefold() in ("sebastianboehler", "sebastian boehler")]
    return {"head": commits[-1], "commit_count": len(commits), "own_commit_count": len(own),
            "by_author": dict(Counter(c["author"] for c in commits)), "commits": commits,
            "warning": "commit date is not experiment execution date; ignored raw and post-HEAD work are excluded"}


def git_footprint() -> list[dict]:
    fields = ("AGENTS.md", "STATUS.md", "docs/agents/research-approach.md")
    rows = []
    for rev in ("0c6724d", "ac0d1c5^", "ac0d1c5", "1afc205", "HEAD"):
        row = {"revision": rev}
        for field in fields:
            process = subprocess.run([GIT, "show", f"{rev}:{field}"], cwd=ROOT,
                                     capture_output=True, text=True)
            row[field] = len(process.stdout.splitlines()) if process.returncode == 0 else None
        files = subprocess.check_output([GIT, "ls-tree", "-r", "--name-only", rev],
                                        cwd=ROOT, text=True).splitlines()
        row["lab_python_files"] = sum(p.startswith("lab/") and p.endswith(".py") for p in files)
        row["lab_non_test_packages"] = sum(p.startswith("lab/") and p.endswith("/__init__.py")
                                          and not p.startswith("lab/tests") for p in files)
        rows.append(row)
    row = {"revision": "working-tree-20260930"}
    for field in fields:
        row[field] = len((ROOT / field).read_text().splitlines())
    row["lab_python_files"] = len(list((ROOT / "lab").rglob("*.py")))
    row["lab_non_test_packages"] = sum("tests" not in p.parts for p in (ROOT / "lab").rglob("__init__.py"))
    return [*rows, row]


def ledger() -> dict:
    record = load("lab/round2_usage.json")
    grouped = {}
    keys = []
    for item in record["entries"]:
        key = (item["provider"], item["resource_id"])
        assert key not in keys, key
        keys.append(key)
        group = grouped.setdefault(item["experiment"], {"hours": 0, "entries": []})
        group["hours"] += item["allocated_gpu_hours_accounted"]
        group["entries"].append(item)
    return {"groups": grouped, "total_recorded_hours": sum(g["hours"] for g in grouped.values()),
            "warning": "partial historical ledger; reservations are not live scheduler state or spend; not entire-project cost"}


def source_closure(groups: list[list[dict]]) -> list[dict]:
    roots = set()
    for pairs in groups:
        for pair in pairs:
            for arm in pair["arms"].values():
                root = next(p for p in (ROOT / arm["raw"]).parents
                            if (p / "deployment.json").is_file())
                roots.add(root)
    result = []
    for root in sorted(roots):
        deployment = json.loads((root / "deployment.json").read_text())
        archive = root / "source.tar.gz"
        assert sha(archive) == deployment["archive_sha256"], archive
        manifest = json.loads((root / "source-manifest.json").read_text())
        with tarfile.open(archive) as bundle:
            for name, expected in manifest.items():
                stream = bundle.extractfile(name)
                assert stream is not None, name
                assert hashlib.sha256(stream.read()).hexdigest() == expected, name
        result.append({"root": str(root.relative_to(ROOT)), "source": deployment["source"],
                       "archive_sha256": deployment["archive_sha256"], "verified_members": len(manifest)})
    return result


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"review_date": "2026-09-30", "early": early_archive(),
              "public_reference": reference_pairs(), "mixed_age": later_pairs("exp109", "20260910-151253"),
              "old_submission": later_pairs("exp112", "20260910-232834"),
              "prefix_reversals": curve_pairs(), "git": git_inventory(), "usage": ledger()}
    for key in ("public_reference", "mixed_age", "old_submission"):
        result[key + "_summary"] = summary([p["delta"] for p in result[key]])
    result["source_closure"] = source_closure([result[key] for key in
                            ("public_reference", "mixed_age", "old_submission", "prefix_reversals")])
    (OUT / "evidence.json").write_text(json.dumps(result, indent=2) + "\n")
    (OUT / "git-footprint.json").write_text(json.dumps(git_footprint(), indent=2) + "\n")
    print(json.dumps({key: result[key] for key in result if key.endswith("_summary")}, indent=2))


if __name__ == "__main__":
    main()

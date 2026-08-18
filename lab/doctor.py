"""Read-only repository freshness and provenance checks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

from lab.analysis.graph import validate_catalog


def latest_experiment_id(catalog: dict) -> str:
    numbers = []
    for node in catalog.get("nodes", []):
        if node.get("type") != "experiment":
            continue
        numbers.extend(int(value) for value in re.findall(r"\d+", str(node.get("id", ""))))
    if not numbers:
        raise ValueError("catalog has no experiment identifiers")
    return f"EXP-{max(numbers):03d}"


def cutoff_drift(paths: tuple[Path, ...], expected: str) -> list[str]:
    issues = []
    for path in paths:
        if not path.is_file() or expected not in path.read_text(encoding="utf-8"):
            issues.append(f"active document cutoff drift: {path} does not mention {expected}")
    return issues


def snapshot_membership_issues(
    source_zip: Path,
    raw_zip: Path,
    source_marker: str,
    raw_marker: str | None = None,
) -> list[str]:
    raw_marker = raw_marker or source_marker
    issues = []
    with zipfile.ZipFile(source_zip) as archive:
        if not any(source_marker in name for name in archive.namelist()):
            issues.append(f"source snapshot missing {source_marker}")
    with zipfile.ZipFile(raw_zip) as archive:
        names = archive.namelist()
        if not any(raw_marker in name and name.endswith("gate_report.json") for name in names):
            issues.append(f"raw snapshot missing {raw_marker} gate")
    return issues


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def submission_manifest_issues(manifest_path: Path, repo_root: Path) -> list[str]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    issues = []
    fields = (
        ("zip_path", "zip_sha256", "zip_sha256"),
        ("source_path", "source_sha256", "source_sha256"),
        ("requirements_path", "requirements_sha256", "requirements_sha256"),
    )
    resolved = {}
    for path_field, hash_field, label in fields:
        path = repo_root / manifest[path_field]
        resolved[path_field] = path
        if not path.is_file():
            issues.append(f"submission {path_field} missing")
        elif _sha256(path) != manifest.get(hash_field):
            issues.append(f"submission {label} mismatch")
    archive_path = resolved["zip_path"]
    if archive_path.is_file():
        with zipfile.ZipFile(archive_path) as archive:
            if archive.namelist() != manifest.get("archive_members"):
                issues.append("submission archive_members mismatch")
    return issues


def run_checks(repo_root: Path) -> list[str]:
    catalog_path = repo_root / "research_artifact/catalog/experiments.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    issues = []
    try:
        validate_catalog(catalog, repo_root)
    except ValueError as error:
        issues.append(str(error))
    expected = latest_experiment_id(catalog)
    policy = (repo_root / "research_artifact/tools/snapshot_policy.py").read_text(encoding="utf-8")
    if f'SNAPSHOT_CUTOFF = "{expected}"' not in policy:
        issues.append(f"snapshot policy cutoff does not equal {expected}")
    active_docs = tuple(
        repo_root / relative
        for relative in (
            "STATUS.md",
            "research_artifact/PAPER.md",
            "research_artifact/src/index.md",
            "technical_report/README.md",
            "technical_report/main.tex",
        )
    )
    issues.extend(cutoff_drift(active_docs, expected))
    issues.extend(
        snapshot_membership_issues(
            repo_root / "research_artifact/src/source_snapshot.zip",
            repo_root / "research_artifact/evidence/raw_snapshot.zip",
            "lab/experiments/exp055/",
            "exp055_selector_fork/results/",
        )
    )
    issues.extend(
        submission_manifest_issues(repo_root / "submissions/current/manifest.json", repo_root)
    )
    if "wandb/" not in (repo_root / ".gitignore").read_text(encoding="utf-8").splitlines():
        issues.append("root W&B runtime directory is not ignored")
    return issues


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    issues = run_checks(root)
    print(json.dumps({"status": "valid" if not issues else "invalid", "issues": issues}, indent=2))
    if issues:
        sys.exit(1)


if __name__ == "__main__":
    main()

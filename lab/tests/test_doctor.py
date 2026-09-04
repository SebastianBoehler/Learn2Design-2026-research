from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

from lab.doctor import (
    snapshot_cutoff_issues,
    snapshot_membership_issues,
    submission_manifest_issues,
)


def test_historical_snapshot_does_not_require_the_latest_live_experiment() -> None:
    source = {"snapshot_cutoff": "EXP-076"}
    assert snapshot_cutoff_issues(source, source, 'SNAPSHOT_CUTOFF = "EXP-076"') == []


def test_snapshot_cutoff_still_rejects_inconsistent_provenance() -> None:
    assert snapshot_cutoff_issues(
        {"snapshot_cutoff": "EXP-076"}, {"snapshot_cutoff": "EXP-075"},
        'SNAPSHOT_CUTOFF = "EXP-074"',
    ) == ["source and raw snapshot cutoffs differ", "snapshot policy cutoff does not equal EXP-076"]
    assert snapshot_cutoff_issues({}, {}, "") == ["source snapshot cutoff is missing or invalid"]


def test_snapshot_membership_requires_latest_source_and_raw_gate(tmp_path: Path) -> None:
    source = tmp_path / "source.zip"
    raw = tmp_path / "raw.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("README.md", "x")
    with zipfile.ZipFile(raw, "w") as archive:
        archive.writestr("old/results/gate_report.json", "{}")
    issues = snapshot_membership_issues(
        source, raw, "lab/experiments/exp055/", "exp055_selector_fork/results/"
    )
    assert len(issues) == 2


def test_submission_manifest_detects_hash_and_member_drift(tmp_path: Path) -> None:
    source = tmp_path / "submission.py"
    requirements = tmp_path / "requirements.txt"
    archive_path = tmp_path / "submission.zip"
    source.write_text("class MyAlgorithm: pass\n")
    requirements.write_text("optax==0.2.8\n")
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.write(source, "submission.py")
        archive.write(requirements, "requirements.txt")
    manifest = {
        "zip_path": str(archive_path.relative_to(tmp_path)),
        "zip_sha256": "0" * 64,
        "source_path": str(source.relative_to(tmp_path)),
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "requirements_path": str(requirements.relative_to(tmp_path)),
        "requirements_sha256": hashlib.sha256(requirements.read_bytes()).hexdigest(),
        "archive_members": ["submission.py", "requirements.txt"],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    assert submission_manifest_issues(path, tmp_path) == ["submission zip_sha256 mismatch"]

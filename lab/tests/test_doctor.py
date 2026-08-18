from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

from lab.doctor import (
    cutoff_drift,
    latest_experiment_id,
    snapshot_membership_issues,
    submission_manifest_issues,
)


def test_latest_experiment_handles_combined_historical_ids() -> None:
    catalog = {
        "nodes": [
            {"id": "EXP-052-053", "type": "experiment"},
            {"id": "EXP-054", "type": "experiment"},
            {"id": "EXP-055", "type": "experiment"},
            {"id": "SUB-48", "type": "submission"},
        ]
    }
    assert latest_experiment_id(catalog) == "EXP-055"


def test_cutoff_drift_reports_stale_active_document(tmp_path: Path) -> None:
    active = tmp_path / "README.md"
    active.write_text("Current evidence cutoff: EXP-048\n")
    assert cutoff_drift((active,), "EXP-055") == [
        f"active document cutoff drift: {active} does not mention EXP-055"
    ]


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

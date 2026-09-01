import hashlib
import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path

import numpy as np
import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from build_snapshot import build_snapshot
from snapshot_policy import DERIVED_VIEWS, LIVE_PATH_MARKER

ROOT = Path(__file__).resolve().parents[2]
HISTORICAL_RAW = ".weco/overnight_a100/exp046_archive_reanchor/results/gate_report.json"
SNAPSHOT_OUTPUTS = (
    "src/source_snapshot.zip",
    "src/source_manifest.json",
    "evidence/raw_snapshot.zip",
    "evidence/manifest.json",
)
PROCEDURAL_RAW_FILES = (
    "run_data/exp063_action_label_audit/preregistration.json",
    "run_data/exp064_h100_probe/attempts/jqqucgqowxxbbj/probe.json",
    "run_data/exp065_role_prior_action_labels/campaign.json",
    "run_data/exp065_role_prior_action_labels/campaign-progress.json",
    "run_data/exp065_role_prior_action_labels/wave_a_summary.json",
    "run_data/exp076_public_naadam/authority_audit.json",
    "run_data/exp076_public_naadam/campaign.json",
    "run_data/exp076_public_naadam/infrastructure/setup.json",
)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _fixture_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    _write(repo / "README.md", "challenge\n")
    _write(repo / "docs/scoring.md", "score\n")
    _write(repo / "learn2design/core.py", "VALUE = 1\n")
    _write(repo / ".weco/overnight_a100/runtime_metrics.py", "VALUE = 2\n")
    _write(
        repo / ".weco/overnight_a100/exp046_archive_reanchor/runner.py",
        "VALUE = 46\n",
    )
    _write(
        repo / HISTORICAL_RAW,
        '{"passed": true}\n',
    )
    checkpoint = BytesIO()
    np.save(checkpoint, np.array([1.0, 2.0]))
    checkpoint_path = repo / ".weco/overnight_a100/exp046_archive_reanchor/results/topology1/fork_state/params.npy"
    checkpoint_path.parent.mkdir(parents=True)
    checkpoint_path.write_bytes(checkpoint.getvalue())
    _write(
        repo / ".weco/overnight_a100/exp047_archive_reanchor_confirmation/runner.py",
        "VALUE = 47\n",
    )
    _write(
        repo / ".weco/overnight_a100/exp047_archive_reanchor_confirmation/results/live.json",
        '{"status": "success"}\n',
    )
    _write(
        repo / ".weco/overnight_a100/exp048_dynamic_archive_timing/runner.py",
        "VALUE = 48\n",
    )
    _write(
        repo / ".weco/overnight_a100/exp048_dynamic_archive_timing/results/live.json",
        '{"status": "running"}\n',
    )
    _write(repo / ".weco/overnight_a100/logs/campaign.log", "secret runtime\n")
    _write(
        repo / ".weco/uifo_adam_proxy/.runs/run-1/exec_output.jsonl",
        '{"step": 1, "status": "failed"}\n',
    )
    _write(
        repo / "run_data/exp062_confident_role_prior/results/gate_report.json",
        '{"passed": false}\n',
    )
    _write(
        repo / "run_data/exp067_policy_hypothesis/preregistration.json",
        '{"objective_evaluations": 0}\n',
    )
    for relative in PROCEDURAL_RAW_FILES:
        _write(repo / relative, "{}\n")
    return repo


def _rewrite_prior_policy(artifact: Path, metadata: dict, extra_path: str | None) -> None:
    archive_path = artifact / "evidence/raw_snapshot.zip"
    manifest_path = artifact / "evidence/manifest.json"
    manifest = json.loads(manifest_path.read_text()) | metadata
    if extra_path:
        with zipfile.ZipFile(archive_path) as archive:
            payloads = {name: archive.read(name) for name in archive.namelist()}
        payloads[extra_path] = b"{}\n"
        with zipfile.ZipFile(archive_path, "w") as archive:
            for name, payload in payloads.items():
                archive.writestr(name, payload)
        manifest["members"].append({"path": extra_path, "bytes": 3, "sha256": hashlib.sha256(b"{}\n").hexdigest()})
        archive_bytes = archive_path.read_bytes()
        manifest |= {
            "archive_bytes": len(archive_bytes),
            "archive_sha256": hashlib.sha256(archive_bytes).hexdigest(),
        }
    manifest_path.write_text(json.dumps(manifest))


def test_snapshot_excludes_live_and_runtime_paths(tmp_path):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"

    build_snapshot(repo, artifact, copy_views=False)

    with zipfile.ZipFile(artifact / "src/source_snapshot.zip") as archive:
        names = archive.namelist()
        assert "README.md" in names
        assert "docs/scoring.md" in names
        assert "learn2design/core.py" in names
        assert any("exp046_archive_reanchor/runner.py" in name for name in names)
        assert any("exp047" in name.lower() for name in names)
        assert any("exp048" in name.lower() for name in names)
        assert not any("/logs/" in f"/{name}" for name in names)

    with zipfile.ZipFile(artifact / "evidence/raw_snapshot.zip") as archive:
        names = archive.namelist()
        assert HISTORICAL_RAW in names
        assert any("exp046_archive_reanchor/results/topology1/fork_state/params.npy" in name for name in names)
        assert ".weco/uifo_adam_proxy/.runs/run-1/exec_output.jsonl" in names
        assert any("exp047" in name.lower() for name in names)
        assert any("exp048" in name.lower() for name in names)
        assert "run_data/exp062_confident_role_prior/results/gate_report.json" in names
        assert "run_data/exp067_policy_hypothesis/preregistration.json" in names
        for relative in PROCEDURAL_RAW_FILES:
            assert relative in names


def test_snapshot_is_byte_deterministic(tmp_path):
    repo = _fixture_repo(tmp_path)
    first = repo / "artifact-a"
    second = repo / "artifact-b"

    build_snapshot(repo, first, copy_views=False)
    build_snapshot(repo, second, copy_views=False)

    for relative in SNAPSHOT_OUTPUTS:
        left = (first / relative).read_bytes()
        right = (second / relative).read_bytes()
        assert hashlib.sha256(left).digest() == hashlib.sha256(right).digest()

    manifest = json.loads((first / "evidence/manifest.json").read_text())
    assert manifest["snapshot_cutoff"] == "EXP-076"
    assert manifest["live_experiment_excluded"] == "none"


def test_exp076_archives_only_a_zero_evaluation_setup_failure():
    with zipfile.ZipFile(ROOT / "research_artifact/evidence/raw_snapshot.zip") as archive:
        campaign = json.loads(archive.read("run_data/exp076_public_naadam/campaign.json"))
        setup_bytes = archive.read("run_data/exp076_public_naadam/infrastructure/setup.json")
        setup = json.loads(setup_bytes)

    failure = campaign["failure_artifact_manifest"]["exp076-setup"]
    assert campaign["status"] == "failed"
    assert campaign["result_manifest"] == {}
    assert campaign["local_evaluator"]["objective_evaluations"] == 0
    assert setup["status"] == "failed"
    assert failure["scientific_success_evidence"] is False
    assert failure["bytes"] == len(setup_bytes)
    assert failure["sha256"] == hashlib.sha256(setup_bytes).hexdigest()


def test_rebuild_preserves_missing_historical_raw_member(tmp_path):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"
    expected = (repo / HISTORICAL_RAW).read_bytes()
    build_snapshot(repo, artifact, copy_views=False)

    (repo / HISTORICAL_RAW).unlink()
    build_snapshot(repo, artifact, copy_views=False)

    with zipfile.ZipFile(artifact / "evidence/raw_snapshot.zip") as archive:
        assert archive.read(HISTORICAL_RAW) == expected
    manifest = json.loads((artifact / "evidence/manifest.json").read_text())
    entry = next(member for member in manifest["members"] if member["path"] == HISTORICAL_RAW)
    assert entry == {
        "path": HISTORICAL_RAW,
        "bytes": len(expected),
        "sha256": hashlib.sha256(expected).hexdigest(),
    }


def test_rebuild_rejects_changed_frozen_raw_member(tmp_path):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"
    build_snapshot(repo, artifact, copy_views=False)
    archive_path = artifact / "evidence/raw_snapshot.zip"
    manifest_path = artifact / "evidence/manifest.json"
    frozen_archive = archive_path.read_bytes()
    frozen_manifest = manifest_path.read_bytes()

    (repo / HISTORICAL_RAW).write_text('{"passed": false}\n')

    with pytest.raises(RuntimeError, match="frozen raw snapshot member changed"):
        build_snapshot(repo, artifact, copy_views=False)

    assert archive_path.read_bytes() == frozen_archive
    assert manifest_path.read_bytes() == frozen_manifest


@pytest.mark.parametrize(
    ("metadata", "extra_path"),
    (
        ({"snapshot_cutoff": "EXP-999"}, None),
        ({"snapshot_cutoff": "EXP-67"}, None),
        ({"live_experiment_excluded": "EXP-live"}, None),
        ({}, f"run_data/{LIVE_PATH_MARKER}/results/row.json"),
        ({"live_experiment_excluded": "EXP-067"}, "run_data/exp067/results/row.json"),
    ),
)
def test_rebuild_rejects_invalid_prior_snapshot_policy(tmp_path, metadata, extra_path):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"
    build_snapshot(repo, artifact, copy_views=False)
    _rewrite_prior_policy(artifact, metadata, extra_path)
    archive_path = artifact / "evidence/raw_snapshot.zip"
    manifest_path = artifact / "evidence/manifest.json"
    prior = (archive_path.read_bytes(), manifest_path.read_bytes())

    with pytest.raises(RuntimeError, match="existing raw snapshot policy"):
        build_snapshot(repo, artifact, copy_views=False)

    assert (archive_path.read_bytes(), manifest_path.read_bytes()) == prior


def test_failed_staging_preserves_authoritative_outputs(tmp_path):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"
    build_snapshot(repo, artifact, copy_views=False)
    frozen = {path: (artifact / path).read_bytes() for path in SNAPSHOT_OUTPUTS}
    _write(repo / "README.md", "changed source\n")
    _write(repo / "run_data/new/results/new.json", "{}\n")
    source, destination = next(iter(DERIVED_VIEWS.items()))
    _write(repo / source, "partial derived view\n")

    with pytest.raises(FileNotFoundError, match="missing derived view"):
        build_snapshot(repo, artifact, copy_views=True)

    assert {path: (artifact / path).read_bytes() for path in SNAPSHOT_OUTPUTS} == frozen
    assert not (artifact / destination).exists()


@pytest.mark.parametrize("corruption", ("manifest_hash", "manifest_bytes", "archive_membership"))
def test_rebuild_rejects_corrupt_prior_raw_snapshot(tmp_path, corruption):
    repo = _fixture_repo(tmp_path)
    artifact = repo / "research_artifact"
    build_snapshot(repo, artifact, copy_views=False)
    archive_path = artifact / "evidence/raw_snapshot.zip"
    manifest_path = artifact / "evidence/manifest.json"

    if corruption in {"manifest_hash", "manifest_bytes"}:
        manifest = json.loads(manifest_path.read_text())
        field, value = (
            ("sha256", "0" * 64) if corruption == "manifest_hash" else ("bytes", manifest["members"][0]["bytes"] + 1)
        )
        manifest["members"][0][field] = value
        manifest_path.write_text(json.dumps(manifest))
    else:
        with zipfile.ZipFile(archive_path, "a") as archive:
            archive.writestr("unexpected-historical-row.json", b"{}\n")
        archive_bytes = archive_path.read_bytes()
        manifest = json.loads(manifest_path.read_text())
        manifest["archive_bytes"] = len(archive_bytes)
        manifest["archive_sha256"] = hashlib.sha256(archive_bytes).hexdigest()
        manifest_path.write_text(json.dumps(manifest))
    corrupt_archive = archive_path.read_bytes()
    corrupt_manifest = manifest_path.read_bytes()

    with pytest.raises(RuntimeError, match="existing raw snapshot"):
        build_snapshot(repo, artifact, copy_views=False)

    assert archive_path.read_bytes() == corrupt_archive
    assert manifest_path.read_bytes() == corrupt_manifest


def test_current_source_claims_do_not_exceed_snapshot_membership() -> None:
    source_index = (ROOT / "research_artifact/src/index.md").read_text()
    with zipfile.ZipFile(ROOT / "research_artifact/src/source_snapshot.zip") as archive:
        members = set(archive.namelist())

    mappings = re.findall(r"^\|[^|]+\|\s*`([^`]+)`\s*\|$", source_index, re.MULTILINE)
    assert mappings
    for target in mappings:
        assert target in members or any(member.startswith(target) for member in members), target

    assert "Source coverage: **partial**" in source_index
    status = (ROOT / "STATUS.md").read_text()
    assert "does not preserve exact executed source for EXP-056--062" in status

import hashlib
import json
from io import BytesIO
import sys
import zipfile
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from build_snapshot import build_snapshot  # noqa: E402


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
        repo / ".weco/overnight_a100/exp046_archive_reanchor/results/gate_report.json",
        '{"passed": true}\n',
    )
    checkpoint = BytesIO()
    np.save(checkpoint, np.array([1.0, 2.0]))
    checkpoint_path = (
        repo
        / ".weco/overnight_a100/exp046_archive_reanchor/results/topology1/fork_state/params.npy"
    )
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
    return repo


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
        assert any("exp046_archive_reanchor/results/gate_report.json" in name for name in names)
        assert any("exp046_archive_reanchor/results/topology1/fork_state/params.npy" in name for name in names)
        assert ".weco/uifo_adam_proxy/.runs/run-1/exec_output.jsonl" in names
        assert any("exp047" in name.lower() for name in names)
        assert any("exp048" in name.lower() for name in names)
        assert "run_data/exp062_confident_role_prior/results/gate_report.json" in names
        assert "run_data/exp067_policy_hypothesis/preregistration.json" in names


def test_snapshot_is_byte_deterministic(tmp_path):
    repo = _fixture_repo(tmp_path)
    first = repo / "artifact-a"
    second = repo / "artifact-b"

    build_snapshot(repo, first, copy_views=False)
    build_snapshot(repo, second, copy_views=False)

    for relative in (
        "src/source_snapshot.zip",
        "src/source_manifest.json",
        "evidence/raw_snapshot.zip",
        "evidence/manifest.json",
    ):
        left = (first / relative).read_bytes()
        right = (second / relative).read_bytes()
        assert hashlib.sha256(left).digest() == hashlib.sha256(right).digest()

    manifest = json.loads((first / "evidence/manifest.json").read_text())
    assert manifest["snapshot_cutoff"] == "EXP-067"
    assert manifest["live_experiment_excluded"] == "none"

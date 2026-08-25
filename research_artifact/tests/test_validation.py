import json
import shutil
import sys
import zipfile
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from build_snapshot import build_snapshot  # noqa: E402
from validate_artifact import ArtifactError, validate_artifact  # noqa: E402


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _artifact(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    _write(repo / "README.md", "challenge\n")
    _write(repo / "docs/scoring.md", "score\n")
    raw = ".weco/overnight_a100/exp046_archive_reanchor/results/gate_report.json"
    _write(repo / raw, '{"passed": true}\n')
    artifact = repo / "research_artifact"
    build_snapshot(repo, artifact, copy_views=False)
    _write(artifact / "PAPER.md", "# Paper\n")
    _write(artifact / "logic/problem.md", "# Problem\n")
    _write(
        artifact / "logic/claims.md",
        "# Claims\n\n## C01 — claim\n\n- **Proof:** E046\n",
    )
    _write(
        artifact / "logic/experiments.md",
        f"# Experiments\n\n## E046 — gate\n\n- **Verifies:** C01\n"
        f"- **Evidence:** `archive:{raw}`\n"
        "- **Evidence:** `source:docs/scoring.md`\n",
    )
    _write(artifact / "logic/constraints.md", "# Constraints\n")
    _write(artifact / "logic/related_work.md", "# Related\n")
    _write(artifact / "src/index.md", "# Source\n")
    _write(artifact / "src/environment.md", "# Environment\n")
    _write(artifact / "trace/exploration_tree.yaml", "tree: []\n")
    _write(artifact / "evidence/README.md", "# Evidence\n")
    return artifact


def test_validates_without_weco_tree(tmp_path):
    artifact = _artifact(tmp_path)
    shutil.rmtree(artifact.parent / ".weco")

    report = validate_artifact(artifact)

    assert report["claims"] == 1
    assert report["experiments"] == 1


def test_rejects_hash_mismatch(tmp_path):
    artifact = _artifact(tmp_path)
    manifest_path = artifact / "evidence/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["members"][0]["sha256"] = "0" * 64
    manifest_path.write_text(json.dumps(manifest))

    with pytest.raises(ArtifactError, match="hash mismatch"):
        validate_artifact(artifact)


def test_rejects_duplicate_archive_member(tmp_path):
    artifact = _artifact(tmp_path)
    archive_path = artifact / "evidence/raw_snapshot.zip"
    member = zipfile.ZipFile(archive_path).namelist()[0]
    with zipfile.ZipFile(archive_path, "a") as archive:
        archive.writestr(member, b"duplicate")

    with pytest.raises(ArtifactError, match="duplicate"):
        validate_artifact(artifact)


def test_rejects_missing_required_layer(tmp_path):
    artifact = _artifact(tmp_path)
    (artifact / "logic/problem.md").unlink()

    with pytest.raises(ArtifactError, match="missing required"):
        validate_artifact(artifact)


def test_rejects_source_index_mapping_outside_snapshot(tmp_path):
    artifact = _artifact(tmp_path)
    _write(
        artifact / "src/index.md",
        "# Source\n\n| Component | Snapshot path |\n"
        "|---|---|\n| missing | `lab/experiments/missing/` |\n",
    )

    with pytest.raises(ArtifactError, match="missing source index mapping"):
        validate_artifact(artifact)

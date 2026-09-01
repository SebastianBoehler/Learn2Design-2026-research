import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

import build_snapshot as snapshot  # noqa: E402
from snapshot_policy import DERIVED_VIEWS, LIVE_PATH_MARKER  # noqa: E402

CORE_OUTPUTS = (
    "src/source_snapshot.zip",
    "src/source_manifest.json",
    "evidence/raw_snapshot.zip",
    "evidence/manifest.json",
)


def _write(path: Path, text: str = "{}\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    _write(repo / "README.md", "challenge\n")
    _write(repo / "docs/scoring.md", "score\n")
    _write(repo / "run_data/exp030/results/row.json")
    return repo


def _add_prior_member(
    artifact: Path, relative: str, *, cutoff: str, excluded: str
) -> None:
    archive_path = artifact / "evidence/raw_snapshot.zip"
    manifest_path = artifact / "evidence/manifest.json"
    with zipfile.ZipFile(archive_path) as archive:
        payloads = {name: archive.read(name) for name in archive.namelist()}
    payload = b"{}\n"
    payloads[relative] = payload
    with zipfile.ZipFile(archive_path, "w") as archive:
        for name, value in payloads.items():
            archive.writestr(name, value)
    manifest = json.loads(manifest_path.read_text())
    manifest["snapshot_cutoff"] = cutoff
    manifest["live_experiment_excluded"] = excluded
    manifest["members"].append(
        {"path": relative, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
    )
    archive_bytes = archive_path.read_bytes()
    manifest["archive_bytes"] = len(archive_bytes)
    manifest["archive_sha256"] = hashlib.sha256(archive_bytes).hexdigest()
    manifest_path.write_text(json.dumps(manifest))


@pytest.mark.parametrize(
    ("relative", "cutoff"),
    (
        ("lab/experiments/exp075/runner.py", "EXP-067"),
        ("lab/experiments/exp069s_action/runner.py", "EXP-067"),
        ("lab/experiments/exp041_042_balanced_campaign/runner.py", "EXP-041"),
        ("run_data/exp075_gate/results/row.json", "EXP-067"),
        ("run_data/exp075r_gate/results/row.json", "EXP-067"),
        (f".weco/uifo_adam_proxy/.runs/{LIVE_PATH_MARKER}/row.json", "EXP-067"),
    ),
)
def test_current_member_policy_rejects_newer_or_live_paths(
    tmp_path, monkeypatch, relative, cutoff
):
    repo = _repo(tmp_path)
    artifact = repo / "research_artifact"
    _write(repo / relative)
    monkeypatch.setattr(snapshot, "SNAPSHOT_CUTOFF", cutoff)

    with pytest.raises(RuntimeError, match="current snapshot policy"):
        snapshot.build_snapshot(repo, artifact, copy_views=False)

    assert not artifact.exists()


@pytest.mark.parametrize(
    ("relative", "cutoff"),
    (
        ("run_data/exp075r_gate/results/row.json", "EXP-067"),
        ("run_data/exp041_042_balanced_campaign/results/row.json", "EXP-041"),
    ),
)
def test_prior_member_cannot_exceed_its_manifest_cutoff(
    tmp_path, monkeypatch, relative, cutoff
):
    repo = _repo(tmp_path)
    artifact = repo / "research_artifact"
    (repo / "run_data/exp030/results/row.json").unlink()
    monkeypatch.setattr(snapshot, "SNAPSHOT_CUTOFF", "EXP-075")
    snapshot.build_snapshot(repo, artifact, copy_views=False)
    _add_prior_member(
        artifact,
        relative,
        cutoff=cutoff,
        excluded="none",
    )
    archive = artifact / "evidence/raw_snapshot.zip"
    manifest = artifact / "evidence/manifest.json"
    frozen = archive.read_bytes(), manifest.read_bytes()

    with pytest.raises(RuntimeError, match="existing raw snapshot policy"):
        snapshot.build_snapshot(repo, artifact, copy_views=False)

    assert (archive.read_bytes(), manifest.read_bytes()) == frozen


@pytest.mark.parametrize(
    ("relative", "excluded"),
    (
        ("run_data/exp030b_gate/results/row.json", "EXP-030"),
        ("run_data/exp041_042_balanced_campaign/results/row.json", "EXP-042"),
    ),
)
def test_declared_exclusion_matches_all_path_experiment_ids(
    tmp_path, monkeypatch, relative, excluded
):
    repo = _repo(tmp_path)
    artifact = repo / "research_artifact"
    monkeypatch.setattr(snapshot, "SNAPSHOT_CUTOFF", "EXP-075")
    snapshot.build_snapshot(repo, artifact, copy_views=False)
    _add_prior_member(
        artifact,
        relative,
        cutoff="EXP-075",
        excluded=excluded,
    )

    with pytest.raises(RuntimeError, match="existing raw snapshot policy"):
        snapshot.build_snapshot(repo, artifact, copy_views=False)


def test_replace_failure_restores_existing_and_removes_new_outputs(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    artifact = repo / "research_artifact"
    snapshot.build_snapshot(repo, artifact, copy_views=False)
    frozen = {path: (artifact / path).read_bytes() for path in CORE_OUTPUTS}
    first_derived = next(iter(DERIVED_VIEWS.values()))
    _write(artifact / first_derived, "frozen derived\n")
    _write(repo / "README.md", "changed source\n")
    _write(repo / "run_data/exp047/results/new.json")
    for source in DERIVED_VIEWS:
        _write(repo / source, "derived\n")

    original_replace = Path.replace
    publications = 0

    def fail_sixth_publication(source, destination):
        nonlocal publications
        if any(part.startswith(f".{artifact.name}-snapshot-") for part in source.parts):
            publications += 1
            if publications == 6:
                raise OSError("injected publication failure")
        return original_replace(source, destination)

    monkeypatch.setattr(Path, "replace", fail_sixth_publication)
    with pytest.raises(OSError, match="injected publication failure"):
        snapshot.build_snapshot(repo, artifact, copy_views=True)

    assert {path: (artifact / path).read_bytes() for path in CORE_OUTPUTS} == frozen
    assert (artifact / first_derived).read_text() == "frozen derived\n"
    assert all(
        not (artifact / destination).exists()
        for destination in DERIVED_VIEWS.values()
        if destination != first_derived
    )

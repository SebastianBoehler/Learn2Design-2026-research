#!/usr/bin/env python3
import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from snapshot_policy import (
    DERIVED_VIEWS,
    LIVE_EXPERIMENT,
    SNAPSHOT_CUTOFF,
    raw_paths,
    source_paths,
)

ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_zip(repo_root: Path, output: Path, paths: list[Path]) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    members = []
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in paths:
            relative = path.relative_to(repo_root).as_posix()
            payload = path.read_bytes()
            info = zipfile.ZipInfo(relative, date_time=ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            info.create_system = 3
            archive.writestr(info, payload, compresslevel=9)
            members.append(
                {"path": relative, "bytes": len(payload), "sha256": _sha256(payload)}
            )
    archive_bytes = output.read_bytes()
    return {
        "archive": output.name,
        "archive_bytes": len(archive_bytes),
        "archive_sha256": _sha256(archive_bytes),
        "live_experiment_excluded": LIVE_EXPERIMENT,
        "members": members,
        "snapshot_cutoff": SNAPSHOT_CUTOFF,
    }


def _copy_views(repo_root: Path, artifact_root: Path) -> list[str]:
    copied = []
    for source_rel, destination_rel in DERIVED_VIEWS.items():
        source = repo_root / source_rel
        if not source.is_file():
            raise FileNotFoundError(f"missing derived view: {source_rel}")
        destination = artifact_root / destination_rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        copied.append(destination_rel)
    return copied


def build_snapshot(
    repo_root: Path, artifact_root: Path, *, copy_views: bool = True
) -> dict:
    repo_root = repo_root.resolve()
    artifact_root = artifact_root.resolve()
    source_manifest = _write_zip(
        repo_root, artifact_root / "src/source_snapshot.zip", source_paths(repo_root)
    )
    evidence_manifest = _write_zip(
        repo_root,
        artifact_root / "evidence/raw_snapshot.zip",
        raw_paths(repo_root),
    )
    if copy_views:
        evidence_manifest["derived_views"] = _copy_views(repo_root, artifact_root)
    _write_json(artifact_root / "src/source_manifest.json", source_manifest)
    _write_json(artifact_root / "evidence/manifest.json", evidence_manifest)
    return {
        "source_members": len(source_manifest["members"]),
        "raw_members": len(evidence_manifest["members"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the completed campaign snapshot")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--artifact-root", type=Path, default=Path("research_artifact")
    )
    args = parser.parse_args()
    report = build_snapshot(args.repo_root, args.artifact_root)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()


#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from snapshot_policy import (
    DERIVED_VIEWS,
    LIVE_EXPERIMENT,
    LIVE_PATH_MARKER,
    SNAPSHOT_CUTOFF,
    raw_paths,
    source_paths,
)

ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
EXPERIMENT_ID = re.compile(r"EXP-(\d{3})\Z")
EXPERIMENT_PATH_TOKEN = re.compile(
    r"(?<![a-z0-9])exp[-_]?\d{3}[a-z]*(?:_\d{3}[a-z]*)*(?![a-z0-9])",
    re.IGNORECASE,
)
EXPERIMENT_NUMBER = re.compile(r"\d{3}")


class SnapshotPolicyError(ValueError):
    pass


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _experiment_number(value: object) -> int:
    match = EXPERIMENT_ID.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        raise SnapshotPolicyError(f"invalid experiment identifier: {value!r}")
    return int(match.group(1))


def _path_experiment_numbers(path: str) -> tuple[int, ...]:
    return tuple(
        int(number)
        for token in EXPERIMENT_PATH_TOKEN.finditer(path)
        for number in EXPERIMENT_NUMBER.findall(token.group())
    )


def _validate_current_paths(paths: set[str]) -> None:
    try:
        cutoff = _experiment_number(SNAPSHOT_CUTOFF)
    except SnapshotPolicyError as error:
        raise RuntimeError(f"current snapshot policy violation: {error}") from error
    for path in sorted(paths):
        if LIVE_PATH_MARKER.lower() in path.lower():
            raise RuntimeError(f"current snapshot policy live path: {path}")
        if any(number > cutoff for number in _path_experiment_numbers(path)):
            raise RuntimeError(f"current snapshot policy newer path: {path}")


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_payload_zip(output: Path, payloads: dict[str, bytes]) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    members = []
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in sorted(payloads):
            payload = payloads[relative]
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


def _existing_raw_payloads(artifact_root: Path) -> dict[str, bytes]:
    archive_path = artifact_root / "evidence/raw_snapshot.zip"
    manifest_path = artifact_root / "evidence/manifest.json"
    if not archive_path.exists() and not manifest_path.exists():
        return {}
    if not archive_path.is_file() or not manifest_path.is_file():
        raise RuntimeError("existing raw snapshot requires both archive and manifest")
    try:
        manifest = json.loads(manifest_path.read_text())
        members = manifest.get("members") if isinstance(manifest, dict) else None
        if not isinstance(members, list):
            raise ValueError("manifest members must be a list")
        declared = {}
        for entry in members:
            if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                raise ValueError("manifest member is invalid")
            path = entry["path"]
            if not path or path in declared:
                raise ValueError("manifest member paths must be unique")
            declared[path] = entry

        archive_bytes = archive_path.read_bytes()
        if manifest.get("archive") != archive_path.name:
            raise ValueError("archive name mismatch")
        if manifest.get("archive_bytes") != len(archive_bytes):
            raise ValueError("archive byte count mismatch")
        if manifest.get("archive_sha256") != _sha256(archive_bytes):
            raise ValueError("archive hash mismatch")
        prior_cutoff = _experiment_number(manifest.get("snapshot_cutoff"))
        if prior_cutoff > _experiment_number(SNAPSHOT_CUTOFF):
            raise SnapshotPolicyError("prior snapshot cutoff is newer than current")
        excluded = manifest.get("live_experiment_excluded")
        excluded_number = None if excluded == "none" else _experiment_number(excluded)

        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError("archive member paths must be unique")
            if set(names) != set(declared):
                raise ValueError("manifest/archive membership mismatch")
            if any(LIVE_PATH_MARKER.lower() in name.lower() for name in names):
                raise SnapshotPolicyError("current live-path marker is archived")
            if any(
                number > prior_cutoff
                for name in names
                for number in _path_experiment_numbers(name)
            ):
                raise SnapshotPolicyError("archive member is newer than prior cutoff")
            if excluded_number is not None:
                archived = any(
                    excluded_number == number
                    for name in names
                    for number in _path_experiment_numbers(name)
                )
                if archived:
                    raise SnapshotPolicyError("declared excluded experiment is archived")
            payloads = {}
            for name in names:
                payload = archive.read(name)
                entry = declared[name]
                if entry.get("bytes") != len(payload):
                    raise ValueError(f"member byte count mismatch: {name}")
                if entry.get("sha256") != _sha256(payload):
                    raise ValueError(f"member hash mismatch: {name}")
                payloads[name] = payload
            return payloads
    except SnapshotPolicyError as error:
        raise RuntimeError(f"existing raw snapshot policy violation: {error}") from error
    except (OSError, ValueError, TypeError, zipfile.BadZipFile) as error:
        raise RuntimeError(f"existing raw snapshot is corrupt: {error}") from error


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


def _publish_staged(staged: Path, artifact_root: Path, outputs: tuple[str, ...]) -> None:
    destinations = {relative: artifact_root / relative for relative in outputs}
    backups = staged / ".publication-backups"
    existing = set()
    for relative, destination in destinations.items():
        if destination.exists():
            if not destination.is_file():
                raise RuntimeError(f"snapshot destination is not a file: {destination}")
            backup = backups / relative
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(destination, backup)
            existing.add(relative)
        destination.parent.mkdir(parents=True, exist_ok=True)
    try:
        for relative, destination in destinations.items():
            (staged / relative).replace(destination)
    except BaseException as publish_error:
        rollback_errors = []
        for relative, destination in destinations.items():
            try:
                if relative in existing:
                    (backups / relative).replace(destination)
                elif destination.exists():
                    destination.unlink()
            except BaseException as rollback_error:
                rollback_errors.append(f"{relative}: {rollback_error}")
        if rollback_errors:
            raise RuntimeError(
                f"snapshot publication rollback failed: {rollback_errors}"
            ) from publish_error
        raise


def build_snapshot(
    repo_root: Path, artifact_root: Path, *, copy_views: bool = True
) -> dict:
    repo_root = repo_root.resolve()
    artifact_root = artifact_root.resolve()
    previous_raw = _existing_raw_payloads(artifact_root)
    current_source = {
        path.relative_to(repo_root).as_posix(): path.read_bytes()
        for path in source_paths(repo_root)
    }
    current_raw = {
        path.relative_to(repo_root).as_posix(): path.read_bytes()
        for path in raw_paths(repo_root)
    }
    _validate_current_paths(current_source.keys() | current_raw.keys())
    changed = sorted(
        path
        for path in previous_raw.keys() & current_raw.keys()
        if previous_raw[path] != current_raw[path]
    )
    if changed:
        raise RuntimeError(f"frozen raw snapshot member changed: {changed[0]}")
    artifact_root.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=f".{artifact_root.name}-snapshot-", dir=artifact_root.parent
    ) as temporary:
        staged = Path(temporary)
        source_manifest = _write_payload_zip(
            staged / "src/source_snapshot.zip", current_source
        )
        evidence_manifest = _write_payload_zip(
            staged / "evidence/raw_snapshot.zip", previous_raw | current_raw
        )
        derived = _copy_views(repo_root, staged) if copy_views else []
        if copy_views:
            evidence_manifest["derived_views"] = derived
        _write_json(staged / "src/source_manifest.json", source_manifest)
        _write_json(staged / "evidence/manifest.json", evidence_manifest)
        outputs = (
            "src/source_snapshot.zip",
            "src/source_manifest.json",
            "evidence/raw_snapshot.zip",
            "evidence/manifest.json",
            *derived,
        )
        _publish_staged(staged, artifact_root, outputs)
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

"""Explicit filesystem and immutable-ZIP sources for EXP-065 evidence."""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath
from typing import Any, Protocol
import zipfile

from .errors import EvidenceError
from .protocol import ARCHIVE_RESET, OPTIMIZER_SEED, ROLE_PRIOR_RESCUE, TOPOLOGY_SEEDS


CAMPAIGN_ROOT = PurePosixPath("run_data/exp065_role_prior_action_labels")
RAW_SNAPSHOT = Path("research_artifact/evidence/raw_snapshot.zip")


class EvidenceSource(Protocol):
    def read_bytes(self, relative: PurePosixPath) -> bytes: ...

    def read_json(self, relative: PurePosixPath) -> dict[str, Any]: ...


class FilesystemEvidenceSource:
    """Read a local raw campaign explicitly for validation or regeneration."""

    def __init__(self, repo_root: Path) -> None:
        self.root = Path(repo_root).resolve()

    def read_bytes(self, relative: PurePosixPath) -> bytes:
        path = self.root / relative
        try:
            return path.read_bytes()
        except OSError as error:
            raise EvidenceError(f"required evidence file is unreadable: {path}") from error

    def read_json(self, relative: PurePosixPath) -> dict[str, Any]:
        return _decode_json(self.read_bytes(relative), relative.as_posix())


class SnapshotEvidenceSource:
    """Read only tracked frozen bytes; never fall back to ambient raw files."""

    def __init__(self, repo_root: Path) -> None:
        self.archive_path = Path(repo_root).resolve() / RAW_SNAPSHOT

    def read_bytes(self, relative: PurePosixPath) -> bytes:
        member = relative.as_posix()
        try:
            with zipfile.ZipFile(self.archive_path) as archive:
                if archive.namelist().count(member) != 1:
                    raise EvidenceError(
                        f"required evidence member is missing or duplicated in {self.archive_path}: {member}"
                    )
                return archive.read(member)
        except EvidenceError:
            raise
        except (OSError, KeyError, zipfile.BadZipFile) as error:
            raise EvidenceError(f"required raw_snapshot.zip is unreadable: {self.archive_path}") from error

    def read_json(self, relative: PurePosixPath) -> dict[str, Any]:
        return _decode_json(self.read_bytes(relative), f"{self.archive_path}!/{relative}")


def required_source_relpaths() -> tuple[PurePosixPath, ...]:
    paths = [
        CAMPAIGN_ROOT / "campaign.json",
        CAMPAIGN_ROOT / "campaign-progress.json",
        CAMPAIGN_ROOT / "wave_a_summary.json",
    ]
    for seed in TOPOLOGY_SEEDS:
        result_root = (
            CAMPAIGN_ROOT / "results" / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"
        )
        paths.extend(
            (
                result_root / "prefix.json",
                result_root / f"tail-{ARCHIVE_RESET}.json",
                result_root / f"tail-{ROLE_PRIOR_RESCUE}.json",
            )
        )
    return tuple(paths)


def _decode_json(payload: bytes, location: str) -> dict[str, Any]:
    try:
        value = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EvidenceError(f"required evidence file is unreadable: {location}") from error
    if not isinstance(value, dict):
        raise EvidenceError(f"evidence payload must be an object: {location}")
    return value

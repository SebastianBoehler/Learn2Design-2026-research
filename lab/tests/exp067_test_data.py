"""Real frozen EXP-065 fixture extraction for mutation tests."""

from __future__ import annotations

import json
from pathlib import Path
import zipfile

from lab.experiments.exp067.evidence import required_source_paths


ROOT = Path(__file__).resolve().parents[2]
RAW_SNAPSHOT = ROOT / "research_artifact/evidence/raw_snapshot.zip"


def copy_exp065_sources(target_root: Path) -> None:
    """Extract the exact tracked raw members into a mutable fixture tree."""
    with zipfile.ZipFile(RAW_SNAPSHOT) as archive:
        for source in required_source_paths(ROOT):
            relative = source.relative_to(ROOT)
            target = target_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(relative.as_posix()))


def replace_json_value(
    path: Path, fields: tuple[str | int, ...], value: object
) -> None:
    payload = json.loads(path.read_text())
    target = payload
    for field in fields[:-1]:
        target = target[field]
    target[fields[-1]] = value
    path.write_text(json.dumps(payload))

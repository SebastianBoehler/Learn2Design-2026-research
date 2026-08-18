"""EXP-055 source identity and atomic JSON helpers."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST = HERE / "expected_source.sha256"
PREREGISTRATIONS = (HERE / "preregistration.md", HERE / "preregistration_restart.md")


def source_paths() -> tuple[Path, ...]:
    return tuple(sorted(HERE.glob("*.py"))) + PREREGISTRATIONS


def campaign_source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in source_paths():
        if not path.is_file():
            raise RuntimeError(f"campaign source missing: {path}")
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def require_expected_fingerprint() -> str:
    actual = campaign_source_fingerprint()
    expected = MANIFEST.read_text(encoding="utf-8").strip()
    if actual != expected:
        raise RuntimeError(
            f"source fingerprint mismatch: expected={expected!r} actual={actual!r}"
        )
    return actual


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)

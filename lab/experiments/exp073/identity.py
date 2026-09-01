"""Source fingerprint for the frozen EXP-073 scaling screen."""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_source.sha256"


def source_paths() -> tuple[Path, ...]:
    dependencies = (
        ROOT / "lab/experiments/exp069/io.py",
        ROOT / "lab/experiments/exp069/remote.py",
        ROOT / "lab/experiments/exp072/optimizer.py",
        ROOT / "lab/experiments/exp072/protocol.py",
    )
    return tuple(sorted(HERE.glob("*.py"))) + (HERE / "preregistration.md",) + dependencies


def source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def require_source(expected: str | None = None) -> str:
    frozen = expected or EXPECTED.read_text(encoding="utf-8").strip()
    actual = source_fingerprint()
    if frozen != actual:
        raise RuntimeError(f"EXP-073 source fingerprint mismatch: expected={frozen} actual={actual}")
    return actual

"""Exact source identity for EXP-081 and submission 48."""

from __future__ import annotations

import hashlib
from pathlib import Path

from . import protocol

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_source.sha256"
CONTROL_SOURCE = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_control_source() -> Path:
    actual = _sha256(CONTROL_SOURCE)
    if actual != protocol.CONTROL_SOURCE_SHA256:
        raise RuntimeError(
            "submission-48 source mismatch: " f"expected={protocol.CONTROL_SOURCE_SHA256} actual={actual}"
        )
    return CONTROL_SOURCE


def source_paths() -> tuple[Path, ...]:
    dependencies = (
        ROOT / "lab/campaigns/durable_json.py",
        ROOT / "lab/campaigns/runtime_provenance.py",
        require_control_source(),
        HERE / "preregistration.md",
    )
    return tuple(sorted(HERE.glob("*.py"))) + dependencies


def source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def require_source(expected: str | None = None) -> str:
    frozen = expected or EXPECTED.read_text(encoding="utf-8").strip()
    actual = source_fingerprint()
    if frozen != actual:
        raise RuntimeError(f"EXP-081 source mismatch: expected={frozen} actual={actual}")
    return actual

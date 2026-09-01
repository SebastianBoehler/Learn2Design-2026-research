"""Source identity for EXP-074 and its frozen scientific dependencies."""

from __future__ import annotations

import hashlib
from pathlib import Path

from lab.experiments.exp072.identity import require_source as require_source072
from lab.experiments.exp073.identity import require_source as require_source073

from . import protocol

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_source.sha256"


def source_paths() -> tuple[Path, ...]:
    dependencies = (
        ROOT / "lab/campaigns/remote_tasks.py",
        ROOT / "lab/campaigns/remote_worker.py",
        ROOT / "lab/campaigns/ssh_remote_tasks.py",
        ROOT / "lab/experiments/exp069/io.py",
        ROOT / "lab/experiments/exp069/remote.py",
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
    require_source072(protocol.EXP072_SOURCE)
    require_source073(protocol.EXP073_SOURCE)
    frozen = expected or EXPECTED.read_text(encoding="utf-8").strip()
    actual = source_fingerprint()
    if frozen != actual:
        raise RuntimeError(f"EXP-074 source fingerprint mismatch: expected={frozen} actual={actual}")
    return actual

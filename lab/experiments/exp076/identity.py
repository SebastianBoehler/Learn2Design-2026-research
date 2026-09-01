"""Campaign source identity for EXP-076."""

from __future__ import annotations

import hashlib
from pathlib import Path

from .authority import OFFICIAL_NAADAM, PUBLIC_RECIPE, ROOT, SUBMISSION48, verify_local_authorities

HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_source.sha256"


def source_paths() -> tuple[Path, ...]:
    shared = (
        ROOT / "lab/campaigns/durable_json.py",
        ROOT / "lab/campaigns/remote_tasks.py",
        ROOT / "lab/campaigns/remote_worker.py",
        ROOT / "lab/campaigns/resilient_remote_tasks.py",
        ROOT / "lab/campaigns/remote_shell.py",
        ROOT / "lab/campaigns/runtime_provenance.py",
        ROOT / "lab/campaigns/runtime_provenance_v2.py",
        ROOT / "lab/campaigns/ssh_remote_tasks.py",
    )
    authorities = (OFFICIAL_NAADAM, PUBLIC_RECIPE, SUBMISSION48)
    experiment = tuple(sorted(HERE.glob("*.py"))) + (HERE / "preregistration.md",)
    return experiment + shared + authorities


def source_fingerprint() -> str:
    verify_local_authorities()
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
    if actual != frozen:
        raise RuntimeError(f"EXP-076 source fingerprint mismatch: expected={frozen} actual={actual}")
    return actual

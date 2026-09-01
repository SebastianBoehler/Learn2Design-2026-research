"""Independent infrastructure identity layered over frozen EXP-076 science."""

import hashlib
from pathlib import Path

from lab.experiments.exp076.identity import ROOT, require_source

HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_retry_source.sha256"


def source_paths() -> tuple[Path, ...]:
    retry = tuple(sorted(HERE.glob("*.py"))) + (HERE / "preregistration.md",)
    shared = (ROOT / "lab/campaigns/resilient_remote_tasks.py",)
    return retry + shared


def retry_source_fingerprint() -> str:
    digest = hashlib.sha256()
    for path in source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def require_retry_source(expected: str | None = None) -> str:
    frozen = expected or EXPECTED.read_text(encoding="utf-8").strip()
    actual = retry_source_fingerprint()
    if actual != frozen:
        raise RuntimeError(f"EXP-076R retry source mismatch: expected={frozen} actual={actual}")
    require_source()
    return actual

"""Independent infrastructure identity layered over frozen EXP-076 science."""

import hashlib
from pathlib import Path

from .authority import OFFICIAL_NAADAM, PUBLIC_RECIPE, ROOT, SUBMISSION48, verify_local_authorities

HERE = Path(__file__).resolve().parent
EXPECTED = HERE / "expected_retry_source.sha256"
FROZEN_HERE = ROOT / "lab/experiments/exp076"
FROZEN_EXPECTED = FROZEN_HERE / "expected_source.sha256"


def frozen_source_paths() -> tuple[Path, ...]:
    shared = tuple(
        ROOT / path
        for path in (
            "lab/campaigns/durable_json.py",
            "lab/campaigns/remote_tasks.py",
            "lab/campaigns/remote_worker.py",
            "lab/campaigns/resilient_remote_tasks.py",
            "lab/campaigns/remote_shell.py",
            "lab/campaigns/runtime_provenance.py",
            "lab/campaigns/runtime_provenance_v2.py",
            "lab/campaigns/ssh_remote_tasks.py",
        )
    )
    experiment = tuple(sorted(FROZEN_HERE.glob("*.py"))) + (FROZEN_HERE / "preregistration.md",)
    return experiment + shared + (OFFICIAL_NAADAM, PUBLIC_RECIPE, SUBMISSION48)


def require_frozen_source(expected: str | None = None) -> str:
    verify_local_authorities()
    frozen = expected or FROZEN_EXPECTED.read_text(encoding="utf-8").strip()
    digest = hashlib.sha256()
    for path in frozen_source_paths():
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    actual = digest.hexdigest()
    if actual != frozen:
        raise RuntimeError(f"frozen EXP-076 source mismatch: expected={frozen} actual={actual}")
    return actual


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
    require_frozen_source()
    return actual

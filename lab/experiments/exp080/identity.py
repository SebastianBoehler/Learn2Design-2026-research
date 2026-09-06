"""Source identity for EXP-080."""

from __future__ import annotations

import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def source_fingerprint() -> str:
    paths = sorted((ROOT / "lab/experiments/exp080").glob("*.py"))
    paths += [
        ROOT / "lab/experiments/exp080/preregistration.md",
        ROOT / "lab/active_trajectory/checkpoint.py",
        ROOT / "lab/active_trajectory/role_prior.py",
        ROOT / "lab/campaigns/durable_json.py",
        ROOT / "lab/campaigns/runtime_provenance.py",
    ]
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def require_source(expected: str) -> str:
    actual = source_fingerprint()
    if actual != expected:
        raise RuntimeError(f"campaign source mismatch: expected {expected}, got {actual}")
    return actual

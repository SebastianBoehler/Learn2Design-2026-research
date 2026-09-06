"""Source and Objective identities for EXP-078."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]


def source_fingerprint() -> str:
    digest = hashlib.sha256()
    paths = sorted((ROOT / "lab/experiments/exp078").glob("*.py"))
    paths += [ROOT / "lab/active_trajectory/role_prior.py", ROOT / "lab/campaigns/clock.py"]
    paths += [ROOT / "lab/experiments/exp078/preregistration.md"]
    for path in sorted(paths):
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def require_source(expected: str) -> str:
    actual = source_fingerprint()
    if actual != expected:
        raise RuntimeError(f"campaign source mismatch: expected {expected}, got {actual}")
    return actual


def problem_hash(objective: object) -> str:
    raw = json.dumps(objective.problem_spec, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def public_contract_hash(objective: object) -> str:
    payload = {"problem_spec": objective.problem_spec,
               "optimization_pairs": objective.optimization_pairs,
               "bounds": np.asarray(objective.bounds, dtype=float).tolist()}
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

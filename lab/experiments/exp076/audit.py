"""Zero-evaluation public-authority and untouched-topology audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import PurePosixPath
import re
import subprocess
import zipfile

from .authority import (
    OFFICIAL_NAADAM,
    OFFICIAL_NAADAM_BLOB,
    OFFICIAL_NAADAM_COMMIT,
    OFFICIAL_NAADAM_SHA256,
    OFFICIAL_HARDWARE,
    OFFICIAL_SPEC_BLOB,
    OFFICIAL_SPEC_SHA256,
    PUBLIC_RECIPE,
    PUBLIC_RECIPE_BLOB,
    PUBLIC_RECIPE_SHA256,
    ROOT,
    UPSTREAM_HEAD,
    verify_local_authorities,
)

TOPOLOGY_PATTERN = re.compile(rb'"topology_seed"\s*:\s*(328|329)\b')
PATH_PATTERN = re.compile(r"(?:topology|seed)[-_]?(328|329)\b", re.IGNORECASE)
RESULT_ROOTS = (ROOT / "run_data", ROOT / ".weco")
RAW_ARCHIVE = ROOT / "research_artifact/evidence/raw_snapshot.zip"
RAW_MANIFEST = ROOT / "research_artifact/evidence/manifest.json"


def _git_source(revision: str, path, expected_blob: str, expected_sha256: str) -> dict[str, str]:
    relative = path.relative_to(ROOT).as_posix()
    blob = subprocess.run(
        ["git", "rev-parse", f"{revision}:{relative}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout.strip()
    if blob != expected_blob:
        raise RuntimeError(f"official source blob drift: {relative}")
    payload = subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=30,
    ).stdout
    if hashlib.sha256(payload).hexdigest() != expected_sha256 or payload != path.read_bytes():
        raise RuntimeError(f"official source bytes drift: {relative}")
    return {"revision": revision, "blob": blob, "sha256": expected_sha256}


def _official_spec() -> bytes:
    blob = subprocess.run(
        ["git", "rev-parse", f"{UPSTREAM_HEAD}:docs/submission.md"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    ).stdout.strip()
    if blob != OFFICIAL_SPEC_BLOB:
        raise RuntimeError("official evaluator specification blob drift")
    payload = subprocess.run(
        ["git", "show", f"{UPSTREAM_HEAD}:docs/submission.md"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=30,
    ).stdout
    if hashlib.sha256(payload).hexdigest() != OFFICIAL_SPEC_SHA256:
        raise RuntimeError("official evaluator specification bytes drift")
    return payload


def _result_path(name: str) -> bool:
    return "results" in PurePosixPath(name).parts and name.endswith(".json")


def _seed_hit(name: str, payload: bytes) -> bool:
    return PATH_PATTERN.search(name) is not None or TOPOLOGY_PATTERN.search(payload) is not None


def _filesystem_rows(roots: tuple = RESULT_ROOTS) -> list[str]:
    matches: list[str] = []
    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.json")):
            relative = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()
            if not _result_path(relative):
                continue
            try:
                payload = path.read_bytes()
            except OSError as error:
                raise RuntimeError(f"cannot audit prior result bytes: {relative}") from error
            if _seed_hit(relative, payload):
                matches.append(f"filesystem:{relative}")
    return matches


def _archive_rows(archive_path=RAW_ARCHIVE, manifest_path=RAW_MANIFEST) -> list[str]:
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    expected_archive = manifest.get("archive_sha256")
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != expected_archive:
        raise RuntimeError("authoritative raw snapshot differs from its manifest")
    members = {row["path"]: row["sha256"] for row in manifest.get("members", [])}
    matches = []
    with zipfile.ZipFile(archive_path) as archive:
        for name in sorted(archive.namelist()):
            if not _result_path(name):
                continue
            payload = archive.read(name)
            if hashlib.sha256(payload).hexdigest() != members.get(name):
                raise RuntimeError(f"raw snapshot member differs from manifest: {name}")
            if _seed_hit(name, payload):
                matches.append(f"archive:{name}")
    return matches


def _prior_rows() -> list[str]:
    return sorted(set((*_filesystem_rows(), *_archive_rows())))


def run_audit() -> dict[str, object]:
    sources = verify_local_authorities()
    source_git_identity = {
        "official_naadam": _git_source(
            OFFICIAL_NAADAM_COMMIT,
            OFFICIAL_NAADAM,
            OFFICIAL_NAADAM_BLOB,
            OFFICIAL_NAADAM_SHA256,
        ),
        "public_recipe": _git_source(
            UPSTREAM_HEAD,
            PUBLIC_RECIPE,
            PUBLIC_RECIPE_BLOB,
            PUBLIC_RECIPE_SHA256,
        ),
    }
    spec = _official_spec().decode("utf-8")
    required = (
        "NVIDIA H100 SXM5 GPU",
        "Intel Xeon Platinum 8468",
        "128 GiB RAM",
        "Ubuntu 22.04 LTS with CUDA 13",
    )
    if any(text not in spec for text in required):
        raise RuntimeError("official evaluator specification content mismatch")
    prior = _prior_rows()
    if prior:
        raise RuntimeError(f"EXP-076 topologies are not untouched: {prior}")
    return {
        "schema_version": 1,
        "audit": "EXP-076-public-naadam-authority",
        "status": "passed_source_and_evaluator_authority",
        "objective_evaluations": 0,
        "source_authority": sources,
        "source_git_identity": source_git_identity,
        "official_spec_sha256": OFFICIAL_SPEC_SHA256,
        "official_hardware": dict(OFFICIAL_HARDWARE),
        "prior_result_rows": prior,
        "organizer_0590_invocation_proven": False,
        "exact_organizer_runtime_proven": False,
        "launch_blocking_identity_mismatch": False,
    }

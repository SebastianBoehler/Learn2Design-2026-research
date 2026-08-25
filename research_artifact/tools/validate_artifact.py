#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path, PurePosixPath


class ArtifactError(RuntimeError):
    pass


REQUIRED = (
    "PAPER.md",
    "logic/problem.md",
    "logic/claims.md",
    "logic/experiments.md",
    "logic/constraints.md",
    "logic/related_work.md",
    "src/index.md",
    "src/environment.md",
    "src/source_snapshot.zip",
    "src/source_manifest.json",
    "trace/exploration_tree.yaml",
    "evidence/README.md",
    "evidence/raw_snapshot.zip",
    "evidence/manifest.json",
)

CLAIM_RE = re.compile(r"^## (C\d+)\b", re.MULTILINE)
EXPERIMENT_RE = re.compile(r"^## (E[A-Z0-9]+)\b", re.MULTILINE)
PROOF_RE = re.compile(r"^- \*\*Proof:\*\*\s*(.+)$", re.MULTILINE)
VERIFY_RE = re.compile(r"^- \*\*Verifies:\*\*\s*(.+)$", re.MULTILINE)
POINTER_RE = re.compile(r"`(archive|source|artifact):([^`]+)`")
SOURCE_INDEX_MAPPING_RE = re.compile(
    r"^\|[^|\n]+\|\s*`([^`\n]+)`\s*\|$", re.MULTILINE
)
LIVE_EXPERIMENT = "live experiment"
LIVE_PATH_TOKEN = "__no_live_experiment__"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_manifest(path: Path) -> dict:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise ArtifactError(f"invalid manifest {path}: {exc}") from exc
    if not isinstance(value, dict) or not isinstance(value.get("members"), list):
        raise ArtifactError(f"invalid manifest structure: {path}")
    return value


def _validate_archive(artifact: Path, archive_rel: str, manifest_rel: str) -> set[str]:
    archive_path = artifact / archive_rel
    manifest = _load_manifest(artifact / manifest_rel)
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ArtifactError(f"duplicate archive member: {archive_rel}")
        if any(LIVE_PATH_TOKEN in name.lower() for name in names):
            raise ArtifactError(f"{LIVE_EXPERIMENT} leaked into {archive_rel}")
        declared = {entry.get("path"): entry for entry in manifest["members"]}
        if len(declared) != len(manifest["members"]):
            raise ArtifactError(f"duplicate manifest member: {manifest_rel}")
        if any(LIVE_PATH_TOKEN in str(name).lower() for name in declared):
            raise ArtifactError(f"{LIVE_EXPERIMENT} leaked into {manifest_rel}")
        archive_bytes = archive_path.read_bytes()
        if _sha256(archive_bytes) != manifest.get("archive_sha256"):
            raise ArtifactError(f"archive hash mismatch: {archive_rel}")
        if set(names) != set(declared):
            raise ArtifactError(f"archive/manifest membership mismatch: {archive_rel}")
        for name in names:
            payload = archive.read(name)
            entry = declared[name]
            if LIVE_PATH_TOKEN in name.lower():
                raise ArtifactError(f"{LIVE_EXPERIMENT} leaked into {manifest_rel}")
            if len(payload) != entry.get("bytes"):
                raise ArtifactError(f"byte count mismatch: {name}")
            if _sha256(payload) != entry.get("sha256"):
                raise ArtifactError(f"member hash mismatch: {name}")
    return set(names)


def _tokens(value: str, prefix: str) -> set[str]:
    return set(re.findall(rf"\b{prefix}[A-Z0-9]+\b", value))


def _validate_source_index(artifact: Path, source_members: set[str]) -> None:
    index_text = (artifact / "src/index.md").read_text()
    for target in SOURCE_INDEX_MAPPING_RE.findall(index_text):
        path = PurePosixPath(target)
        valid_target = target and not path.is_absolute() and ".." not in path.parts
        resolves = target in source_members or any(
            member.startswith(target) for member in source_members
        )
        if not valid_target or not resolves:
            raise ArtifactError(f"missing source index mapping: {target}")


def _validate_links(
    artifact: Path, raw_members: set[str], source_members: set[str]
) -> tuple[int, int]:
    claims_text = (artifact / "logic/claims.md").read_text()
    experiments_text = (artifact / "logic/experiments.md").read_text()
    claims = set(CLAIM_RE.findall(claims_text))
    experiments = set(EXPERIMENT_RE.findall(experiments_text))
    if not claims or not experiments:
        raise ArtifactError("claims and experiments must be nonempty")
    for proof in PROOF_RE.findall(claims_text):
        missing = _tokens(proof, "E") - experiments
        if missing:
            raise ArtifactError(f"unknown experiment proof: {sorted(missing)}")
    for verifies in VERIFY_RE.findall(experiments_text):
        missing = _tokens(verifies, "C") - claims
        if missing:
            raise ArtifactError(f"unknown claim reference: {sorted(missing)}")
    for kind, target in POINTER_RE.findall(experiments_text):
        if kind == "archive" and target not in raw_members:
            raise ArtifactError(f"missing raw evidence pointer: {target}")
        if kind == "source" and target not in source_members:
            raise ArtifactError(f"missing source pointer: {target}")
        if kind == "artifact" and not (artifact / target).is_file():
            raise ArtifactError(f"missing artifact pointer: {target}")
    return len(claims), len(experiments)


def validate_artifact(artifact: Path) -> dict:
    artifact = artifact.resolve()
    missing = [relative for relative in REQUIRED if not (artifact / relative).is_file()]
    if missing:
        raise ArtifactError(f"missing required files: {missing}")
    source_members = _validate_archive(
        artifact, "src/source_snapshot.zip", "src/source_manifest.json"
    )
    raw_members = _validate_archive(
        artifact, "evidence/raw_snapshot.zip", "evidence/manifest.json"
    )
    _validate_source_index(artifact, source_members)
    claims, experiments = _validate_links(artifact, raw_members, source_members)
    return {
        "claims": claims,
        "experiments": experiments,
        "raw_members": len(raw_members),
        "source_members": len(source_members),
        "status": "valid",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a research artifact")
    parser.add_argument("artifact", nargs="?", type=Path, default=Path("research_artifact"))
    args = parser.parse_args()
    print(json.dumps(validate_artifact(args.artifact), sort_keys=True))


if __name__ == "__main__":
    main()

"""Private, deployment-wide nonce reservations for Slurm controllers."""

from __future__ import annotations

import json
import os
from pathlib import Path
import stat

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_spec import SlurmJobSpec


def ensure_private_directory(path: Path) -> None:
    """Create and verify one controller-owned mode-0700 directory."""
    if not path.is_absolute():
        raise ValueError(f"private controller directory must be absolute: {path}")
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    metadata = path.lstat()
    if path.is_symlink() or not stat.S_ISDIR(metadata.st_mode):
        raise RuntimeError(f"private controller path is not a real directory: {path}")
    if metadata.st_uid != os.getuid():
        raise RuntimeError(f"private controller directory has the wrong owner: {path}")
    if stat.S_IMODE(metadata.st_mode) != 0o700:
        os.chmod(path, 0o700)
        if stat.S_IMODE(path.lstat().st_mode) != 0o700:
            raise RuntimeError(f"private controller directory must have mode 0700: {path}")


def _read_object(path: Path) -> dict[str, object]:
    metadata = path.lstat()
    if path.is_symlink() or not stat.S_ISREG(metadata.st_mode):
        raise RuntimeError(f"durable nonce reservation is not a real file: {path}")
    if metadata.st_uid != os.getuid() or stat.S_IMODE(metadata.st_mode) != 0o600:
        raise RuntimeError(f"durable nonce reservation must be owner-only: {path}")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"durable nonce reservation is not an object: {path}")
    return value


def reservation_path(control_root: Path, spec: SlurmJobSpec) -> Path:
    return control_root / spec.cluster / spec.user / f"{spec.submission_nonce}.json"


def reserve_nonce(control_root: Path, spec: SlurmJobSpec, attempt: dict[str, object]) -> None:
    """Atomically reserve a cluster/user/nonce exactly once."""
    ensure_private_directory(control_root)
    ensure_private_directory(control_root / spec.cluster)
    ensure_private_directory(control_root / spec.cluster / spec.user)
    path = reservation_path(control_root, spec)
    write_json_durable_no_clobber(path, attempt)
    if _read_object(path) != attempt:
        raise RuntimeError("durable Slurm nonce reservation readback mismatch")


def require_nonce_reservation(control_root: Path, spec: SlurmJobSpec, attempt: dict[str, object]) -> None:
    """Require recovery to bind to the exact deployment-wide reservation."""
    ensure_private_directory(control_root)
    ensure_private_directory(control_root / spec.cluster)
    ensure_private_directory(control_root / spec.cluster / spec.user)
    path = reservation_path(control_root, spec)
    if not path.exists() or _read_object(path) != attempt:
        raise RuntimeError("durable Slurm nonce reservation mismatch")

"""Zero-evaluation evaluator and accelerator provenance for GPU campaigns."""

from __future__ import annotations

import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
from pathlib import Path
import subprocess
from io import StringIO
from typing import Any

SCHEMA = "learn2design.runtime-provenance.v1"
PACKAGES = (
    "dfbench",
    "differometor",
    "jax",
    "jaxlib",
    "jax-cuda12-plugin",
    "jax-cuda12-pjrt",
    "absl-py",
    "jaxtyping",
    "ml_dtypes",
    "optax",
    "opt_einsum",
    "numpy",
    "scipy",
    "h5py",
    "nvidia-cublas-cu12",
    "nvidia-cuda-cupti-cu12",
    "nvidia-cuda-nvcc-cu12",
    "nvidia-cuda-nvrtc-cu12",
    "nvidia-cuda-runtime-cu12",
    "nvidia-cudnn-cu12",
    "nvidia-cufft-cu12",
    "nvidia-cusolver-cu12",
    "nvidia-cusparse-cu12",
    "nvidia-nccl-cu12",
    "nvidia-nvjitlink-cu12",
    "nvidia-nvshmem-cu12",
    "wadler_lindig",
)
EVALUATOR_PACKAGES = ("dfbench", "differometor")
ENVIRONMENT_KEYS = (
    "CUBLAS_WORKSPACE_CONFIG",
    "CUDA_LAUNCH_BLOCKING",
    "CUDA_MODULE_LOADING",
    "CUDA_VISIBLE_DEVICES",
    "JAX_DEFAULT_MATMUL_PRECISION",
    "JAX_ENABLE_X64",
    "JAX_PLATFORMS",
    "NVIDIA_TF32_OVERRIDE",
    "PYTHONHASHSEED",
    "XLA_FLAGS",
    "XLA_PYTHON_CLIENT_ALLOCATOR",
    "XLA_PYTHON_CLIENT_MEM_FRACTION",
    "XLA_PYTHON_CLIENT_PREALLOCATE",
)


def canonical_fingerprint(value: Any) -> str:
    encoded = json.dumps(value, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()
    return hashlib.sha256(encoded).hexdigest()


def source_tree_fingerprint(root: Path) -> str:
    """Hash importable Python sources without caches or platform paths."""
    digest = hashlib.sha256()
    paths = sorted(path for path in root.rglob("*.py") if "__pycache__" not in path.parts)
    if not paths:
        raise RuntimeError(f"no Python sources found under {root}")
    for path in paths:
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def package_source_fingerprint(package: str) -> str:
    spec = importlib.util.find_spec(package)
    if spec is None or not spec.submodule_search_locations:
        raise RuntimeError(f"cannot locate package source: {package}")
    locations = list(spec.submodule_search_locations)
    if len(locations) != 1:
        raise RuntimeError(f"package has ambiguous source roots: {package}")
    return source_tree_fingerprint(Path(locations[0]))


def _normalized_record_sha256(record: str) -> str:
    rows = []
    for path, digest, size in csv.reader(StringIO(record)):
        parts = Path(path).parts
        generated = "__pycache__" in parts or path.endswith((".pyc", ".pyo"))
        installer_state = Path(path).name in {"INSTALLER", "REQUESTED", "direct_url.json"}
        if not generated and not installer_state:
            rows.append((path, digest, size))
    return canonical_fingerprint(sorted(rows))


def _distribution_identity(name: str) -> dict[str, str] | None:
    try:
        distribution = importlib.metadata.distribution(name)
    except importlib.metadata.PackageNotFoundError:
        return None
    record = distribution.read_text("RECORD")
    metadata = distribution.read_text("METADATA")
    if record is None or metadata is None:
        raise RuntimeError(f"distribution lacks RECORD or METADATA: {name}")
    return {
        "version": distribution.version,
        "normalized_record_sha256": _normalized_record_sha256(record),
        "metadata_sha256": hashlib.sha256(metadata.encode()).hexdigest(),
    }


def _resolved_distribution_inventory() -> dict[str, dict[str, str | None]]:
    inventory = {}
    for distribution in importlib.metadata.distributions():
        name = distribution.metadata.get("Name")
        if not name:
            raise RuntimeError("installed distribution lacks a canonical name")
        record = distribution.read_text("RECORD")
        metadata = distribution.read_text("METADATA")
        metadata_file = "METADATA"
        if metadata is None:
            metadata = distribution.read_text("PKG-INFO")
            metadata_file = "PKG-INFO" if metadata is not None else None
        inventory[name.lower().replace("_", "-")] = {
            "version": distribution.version,
            "record_sha256": hashlib.sha256(record.encode()).hexdigest() if record is not None else None,
            "normalized_record_sha256": _normalized_record_sha256(record) if record is not None else None,
            "metadata_sha256": hashlib.sha256(metadata.encode()).hexdigest() if metadata is not None else None,
            "metadata_file": metadata_file,
        }
    return dict(sorted(inventory.items()))


def _command(argv: list[str]) -> str | None:
    try:
        return subprocess.run(
            argv,
            check=True,
            capture_output=True,
            text=True,
            timeout=20,
        ).stdout.strip()
    except (FileNotFoundError, subprocess.SubprocessError):
        return None


def _device_identity(device: Any) -> dict[str, Any]:
    client = getattr(device, "client", None)
    return {
        "id": int(device.id),
        "process_index": int(device.process_index),
        "platform": str(device.platform),
        "device_kind": str(device.device_kind),
        "platform_version": str(getattr(client, "platform_version", "unknown")),
        "runtime_type": str(getattr(client, "runtime_type", "unknown")),
    }


def collect_runtime_provenance() -> dict[str, Any]:
    """Collect identity metadata without constructing or evaluating an Objective."""
    import jax

    packages = {name: _distribution_identity(name) for name in PACKAGES}
    evaluator_sources = {name: package_source_fingerprint(name) for name in EVALUATOR_PACKAGES}
    evaluator_fingerprint = canonical_fingerprint(
        {
            "packages": {name: packages[name] for name in EVALUATOR_PACKAGES},
            "sources": evaluator_sources,
        }
    )
    payload: dict[str, Any] = {
        "schema": SCHEMA,
        "process": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "packages": packages,
        "resolved_distributions": _resolved_distribution_inventory(),
        "evaluator_sources": evaluator_sources,
        "evaluator_fingerprint": evaluator_fingerprint,
        "jax": {
            "default_backend": jax.default_backend(),
            "enable_x64": bool(jax.config.jax_enable_x64),
            "devices": [_device_identity(device) for device in jax.devices()],
        },
        "environment": {name: os.environ.get(name) for name in ENVIRONMENT_KEYS},
        "nvidia_smi": _command(
            [
                "nvidia-smi",
                "--query-gpu=name,uuid,memory.total,driver_version,compute_cap,pci.bus_id",
                "--format=csv,noheader,nounits",
            ]
        ),
    }
    return payload | {"runtime_fingerprint": canonical_fingerprint(payload)}


def validate_runtime_provenance(
    value: dict[str, Any],
    *,
    expected_runtime: str | None = None,
    expected_evaluator: str | None = None,
) -> None:
    """Fail closed when metadata is malformed, self-inconsistent, or drifted."""
    if value.get("schema") != SCHEMA:
        raise ValueError("runtime provenance schema mismatch")
    runtime = value.get("runtime_fingerprint")
    evaluator = value.get("evaluator_fingerprint")
    for fingerprint, label in ((runtime, "runtime"), (evaluator, "evaluator")):
        if not isinstance(fingerprint, str) or len(fingerprint) != 64:
            raise ValueError(f"{label} fingerprint must be SHA-256")
    payload = {key: item for key, item in value.items() if key != "runtime_fingerprint"}
    if canonical_fingerprint(payload) != runtime:
        raise ValueError("runtime provenance fingerprint mismatch")
    sources = value.get("evaluator_sources")
    packages = value.get("packages")
    if not isinstance(sources, dict) or not isinstance(packages, dict):
        raise ValueError("runtime provenance lacks evaluator package identity")
    expected_evaluator_payload = {
        "packages": {name: packages.get(name) for name in EVALUATOR_PACKAGES},
        "sources": {name: sources.get(name) for name in EVALUATOR_PACKAGES},
    }
    if canonical_fingerprint(expected_evaluator_payload) != evaluator:
        raise ValueError("evaluator provenance fingerprint mismatch")
    if expected_runtime is not None and runtime != expected_runtime:
        raise ValueError("runtime fingerprint drift")
    if expected_evaluator is not None and evaluator != expected_evaluator:
        raise ValueError("evaluator fingerprint drift")

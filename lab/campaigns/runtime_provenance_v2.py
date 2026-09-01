"""CUDA-13 and host-aware, zero-evaluation runtime provenance."""

from __future__ import annotations

import csv
from io import StringIO
import json
import os
from pathlib import Path
import platform
import re
import shutil
from typing import Any

from . import runtime_provenance as v1

SCHEMA = "learn2design.runtime-provenance.v2"
GPU_ID = "NVIDIA H100 80GB HBM3"
CUDA_PACKAGES = (
    "jax-cuda13-plugin",
    "jax-cuda13-pjrt",
    "nvidia-cublas",
    "nvidia-cuda-cupti",
    "nvidia-cuda-nvcc",
    "nvidia-cuda-nvrtc",
    "nvidia-cuda-runtime",
    "nvidia-cudnn-cu13",
    "nvidia-cufft",
    "nvidia-cusolver",
    "nvidia-cusparse",
    "nvidia-nccl-cu13",
    "nvidia-nvjitlink",
    "nvidia-nvshmem-cu13",
    "nvidia-nvvm",
)


def _os_release(path: Path = Path("/etc/os-release")) -> dict[str, str]:
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.lower()] = value.strip().strip('"')
    return values


def _cpu_model() -> str | None:
    value = v1._command(["lscpu", "--json"])
    if value:
        try:
            rows = json.loads(value).get("lscpu", [])
            fields = {row.get("field", "").rstrip(":"): row.get("data") for row in rows}
            if fields.get("Model name"):
                return str(fields["Model name"])
        except (TypeError, ValueError):
            pass
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        match = re.search(r"^model name\s*:\s*(.+)$", cpuinfo.read_text(errors="replace"), re.MULTILINE)
        if match:
            return match.group(1).strip()
    return platform.processor() or None


def _memory_gib() -> float | None:
    meminfo = Path("/proc/meminfo")
    if not meminfo.is_file():
        return None
    match = re.search(r"^MemTotal:\s*(\d+)\s+kB$", meminfo.read_text(), re.MULTILINE)
    return int(match.group(1)) / 1024**2 if match else None


def _cuda_major(nvcc: str | None, devices: list[dict[str, Any]]) -> int | None:
    for text in (nvcc, *(str(device.get("platform_version", "")) for device in devices)):
        if not text:
            continue
        compact = re.search(r"cuda\s*(1[0-9])\d{3}", text, re.IGNORECASE)
        if compact:
            return int(compact.group(1))
        match = re.search(r"(?:release|cuda[^0-9]*)\s*(\d+)(?:\.\d+)?", text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def collect_runtime_provenance_v2() -> dict[str, Any]:
    """Collect evaluator, GPU, CUDA, OS, CPU, RAM, and disk facts."""
    base = v1.collect_runtime_provenance()
    payload = {key: value for key, value in base.items() if key != "runtime_fingerprint"}
    payload["schema"] = SCHEMA
    packages = dict(payload["packages"])
    packages.update({name: v1._distribution_identity(name) for name in CUDA_PACKAGES})
    payload["packages"] = packages
    nvcc = v1._command(["nvcc", "--version"])
    gpu_identity = _gpu_identity(payload.get("nvidia_smi"))
    payload["gpu_identity"] = gpu_identity
    payload["cuda"] = {
        "major": _cuda_major(nvcc, payload["jax"]["devices"]),
        "nvcc": nvcc,
        "driver_version": gpu_identity.get("driver_version") if gpu_identity else None,
    }
    disk = shutil.disk_usage("/")
    payload["host"] = {
        "os": _os_release(),
        "cpu_count": os.cpu_count(),
        "cpu_model": _cpu_model(),
        "memory_gib": _memory_gib(),
        "root_disk_total_gib": disk.total / 1024**3,
    }
    return payload | {"runtime_fingerprint": v1.canonical_fingerprint(payload)}


def _gpu_identity(nvidia_smi: object) -> dict[str, object] | None:
    if not isinstance(nvidia_smi, str):
        return None
    rows = list(csv.reader(StringIO(nvidia_smi)))
    if len(rows) != 1 or len(rows[0]) != 6:
        return None
    name, uuid, memory, driver, compute_capability, pci_bus_id = (field.strip() for field in rows[0])
    try:
        memory_mib = int(memory)
    except ValueError:
        return None
    return {
        "name": name,
        "uuid": uuid,
        "memory_mib": memory_mib,
        "driver_version": driver,
        "compute_capability": compute_capability,
        "pci_bus_id": pci_bus_id,
    }


def _host_report(value: dict[str, Any]) -> dict[str, Any]:
    host = value.get("host") if isinstance(value.get("host"), dict) else {}
    os_row = host.get("os") if isinstance(host.get("os"), dict) else {}
    jax = value["jax"]
    cuda = value["cuda"]
    devices = jax.get("devices", [])
    gpu_match = (
        jax.get("default_backend") == "gpu"
        and len(devices) == 1
        and isinstance(devices[0], dict)
        and devices[0].get("device_kind") == GPU_ID
    )
    identity = value.get("gpu_identity")
    nvidia_smi_match = (
        isinstance(identity, dict)
        and identity.get("name") == GPU_ID
        and str(identity.get("uuid", "")).startswith("GPU-")
        and isinstance(identity.get("memory_mib"), int)
        and identity["memory_mib"] >= 79_000
        and bool(identity.get("driver_version"))
        and identity.get("driver_version") == cuda.get("driver_version")
        and bool(identity.get("pci_bus_id"))
    )
    cuda_match = cuda.get("major") == 13
    packages = value.get("packages") if isinstance(value.get("packages"), dict) else {}
    cuda_packages_match = all(
        isinstance(packages.get(name), dict) and packages[name].get("version") == "0.9.0.1"
        for name in ("jax-cuda13-plugin", "jax-cuda13-pjrt")
    )
    os_match = os_row.get("id") == "ubuntu" and os_row.get("version_id") == "22.04"
    mismatches = []
    if host.get("cpu_count") != 16:
        mismatches.append("cpu_count")
    if "8468" not in str(host.get("cpu_model", "")):
        mismatches.append("cpu_model")
    memory = host.get("memory_gib")
    if not isinstance(memory, (int, float)) or not 124 <= float(memory) <= 132:
        mismatches.append("memory_gib")
    disk = host.get("root_disk_total_gib")
    if not isinstance(disk, (int, float)) or not 36 <= float(disk) <= 44:
        mismatches.append("root_disk_total_gib")
    return {
        "blocking_match": gpu_match and nvidia_smi_match and cuda_match and cuda_packages_match and os_match,
        "gpu_match": gpu_match,
        "nvidia_smi_match": nvidia_smi_match,
        "cuda_match": cuda_match,
        "cuda_packages_match": cuda_packages_match,
        "os_match": os_match,
        "advertised_organizer_host_fields_match": not mismatches,
        "host_mismatches": mismatches,
    }


def validate_runtime_provenance_v2(
    value: dict[str, Any],
    *,
    expected_runtime: str | None = None,
    expected_evaluator: str | None = None,
) -> dict[str, Any]:
    """Validate identity; block GPU/CUDA/OS drift and label host drift."""
    if value.get("schema") != SCHEMA:
        raise ValueError("runtime provenance v2 schema mismatch")
    runtime = value.get("runtime_fingerprint")
    payload = {key: item for key, item in value.items() if key != "runtime_fingerprint"}
    if not isinstance(runtime, str) or v1.canonical_fingerprint(payload) != runtime:
        raise ValueError("runtime provenance fingerprint mismatch")
    packages, sources = value.get("packages"), value.get("evaluator_sources")
    if not isinstance(packages, dict) or not isinstance(sources, dict):
        raise ValueError("runtime provenance lacks evaluator identity")
    evaluator_payload = {
        "packages": {name: packages.get(name) for name in v1.EVALUATOR_PACKAGES},
        "sources": {name: sources.get(name) for name in v1.EVALUATOR_PACKAGES},
    }
    evaluator = value.get("evaluator_fingerprint")
    if v1.canonical_fingerprint(evaluator_payload) != evaluator:
        raise ValueError("evaluator provenance fingerprint mismatch")
    if expected_runtime is not None and runtime != expected_runtime:
        raise ValueError("runtime fingerprint drift")
    if expected_evaluator is not None and evaluator != expected_evaluator:
        raise ValueError("evaluator fingerprint drift")
    if not isinstance(value.get("jax"), dict) or not isinstance(value.get("cuda"), dict):
        raise ValueError("runtime lacks JAX or CUDA identity")
    report = _host_report(value)
    if not report["gpu_match"]:
        raise ValueError("runtime requires exact NVIDIA H100 80GB HBM3")
    if not report["nvidia_smi_match"]:
        raise ValueError("runtime requires one exact UUID-bound H100 nvidia-smi identity")
    if not report["cuda_match"]:
        raise ValueError("runtime requires CUDA major 13")
    if not report["cuda_packages_match"]:
        raise ValueError("runtime requires pinned CUDA 13 JAX packages")
    if not report["os_match"]:
        raise ValueError("runtime requires Ubuntu 22.04")
    return report

from __future__ import annotations

import pytest

from lab.campaigns.runtime_provenance import canonical_fingerprint
from lab.campaigns.runtime_provenance_v2 import (
    SCHEMA,
    validate_runtime_provenance_v2,
)
from lab.experiments.exp076 import resource


def _provenance(*, os_version: str = "22.04", cpu_count: int = 26) -> dict:
    packages = {
        "dfbench": {"version": "0.3.3"},
        "differometor": {"version": "0.0.5"},
        "jax-cuda13-plugin": {"version": "0.9.0.1"},
        "jax-cuda13-pjrt": {"version": "0.9.0.1"},
    }
    sources = {"dfbench": "a" * 64, "differometor": "b" * 64}
    evaluator = canonical_fingerprint(
        {
            "packages": {name: packages[name] for name in ("dfbench", "differometor")},
            "sources": sources,
        }
    )
    payload = {
        "schema": SCHEMA,
        "process": {"python": "3.12.0", "platform": "Linux", "machine": "x86_64"},
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
        "jax": {"default_backend": "gpu", "devices": [{"device_kind": resource.GPU_ID}]},
        "host": {
            "os": {"id": "ubuntu", "version_id": os_version},
            "cpu_count": cpu_count,
            "cpu_model": "AMD EPYC",
            "memory_gib": 251.0,
            "root_disk_total_gib": 40.0,
        },
        "cuda": {"major": 13, "driver_version": "580.126.09"},
        "gpu_identity": {
            "name": resource.GPU_ID,
            "uuid": "GPU-01234567-89ab-cdef-0123-456789abcdef",
            "memory_mib": 81_559,
            "driver_version": "580.126.09",
            "compute_capability": "9.0",
            "pci_bus_id": "00000000:01:00.0",
        },
    }
    return payload | {"runtime_fingerprint": canonical_fingerprint(payload)}


def test_runtime_v2_blocks_gpu_cuda_os_drift_but_labels_host_difference() -> None:
    report = validate_runtime_provenance_v2(_provenance())
    assert report["blocking_match"] is True
    assert report["advertised_organizer_host_fields_match"] is False
    assert report["nvidia_smi_match"] is True
    assert set(report["host_mismatches"]) == {"cpu_count", "cpu_model", "memory_gib"}

    with pytest.raises(ValueError, match="Ubuntu 22.04"):
        validate_runtime_provenance_v2(_provenance(os_version="24.04"))

    missing_plugin = _provenance()
    missing_plugin["packages"]["jax-cuda13-plugin"] = None
    payload = {key: item for key, item in missing_plugin.items() if key != "runtime_fingerprint"}
    missing_plugin["runtime_fingerprint"] = canonical_fingerprint(payload)
    with pytest.raises(ValueError, match="CUDA 13 JAX packages"):
        validate_runtime_provenance_v2(missing_plugin)

    missing_gpu_identity = _provenance()
    missing_gpu_identity["gpu_identity"] = None
    payload = {key: item for key, item in missing_gpu_identity.items() if key != "runtime_fingerprint"}
    missing_gpu_identity["runtime_fingerprint"] = canonical_fingerprint(payload)
    with pytest.raises(ValueError, match="UUID-bound H100"):
        validate_runtime_provenance_v2(missing_gpu_identity)

    malformed = _provenance()
    malformed["jax"] = None
    payload = {key: item for key, item in malformed.items() if key != "runtime_fingerprint"}
    malformed["runtime_fingerprint"] = canonical_fingerprint(payload)
    with pytest.raises(ValueError, match="runtime lacks JAX or CUDA identity"):
        validate_runtime_provenance_v2(malformed)

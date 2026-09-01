from __future__ import annotations

from pathlib import Path

import pytest

from lab.campaigns.runtime_provenance import (
    ENVIRONMENT_KEYS,
    PACKAGES,
    _normalized_record_sha256,
    canonical_fingerprint,
    collect_runtime_provenance,
    source_tree_fingerprint,
    validate_runtime_provenance,
)
from lab.experiments.exp075 import probe
from lab.experiments.exp075.setup_runner import PACKAGES as SETUP_PACKAGES


def _provenance() -> dict:
    sources = {"dfbench": "a" * 64, "differometor": "b" * 64}
    packages = {
        "dfbench": {"version": "0.3.3", "normalized_record_sha256": "c" * 64},
        "differometor": {"version": "0.0.5", "normalized_record_sha256": "d" * 64},
    }
    evaluator = canonical_fingerprint({"packages": packages, "sources": sources})
    payload = {
        "schema": "learn2design.runtime-provenance.v1",
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
        "process": {"python": "3.11.0"},
        "jax": {"default_backend": "gpu"},
        "environment": {},
        "nvidia_smi": "NVIDIA A100-SXM4-80GB",
    }
    return payload | {"runtime_fingerprint": canonical_fingerprint(payload)}


def test_source_tree_fingerprint_detects_evaluator_drift(tmp_path: Path) -> None:
    package = tmp_path / "package"
    package.mkdir()
    source = package / "evaluator.py"
    source.write_text("VALUE = 1\n", encoding="utf-8")
    first = source_tree_fingerprint(package)

    source.write_text("VALUE = 2\n", encoding="utf-8")

    assert source_tree_fingerprint(package) != first


def test_normalized_record_ignores_installer_and_bytecode_state() -> None:
    wheel = "pkg/code.py,sha256=abc,10\npkg-1.dist-info/METADATA,sha256=def,20\n"
    uv = wheel + "pkg-1.dist-info/INSTALLER,sha256=uv,2\n"
    pip = wheel + "pkg-1.dist-info/INSTALLER,sha256=pip,4\npkg/__pycache__/code.cpython-311.pyc,,\n"

    assert _normalized_record_sha256(uv) == _normalized_record_sha256(pip)


def test_runtime_provenance_rejects_self_inconsistent_metadata() -> None:
    value = _provenance()
    value["nvidia_smi"] = "different GPU"

    with pytest.raises(ValueError, match="runtime provenance fingerprint mismatch"):
        validate_runtime_provenance(value)


def test_runtime_provenance_rejects_evaluator_or_runtime_drift() -> None:
    value = _provenance()

    with pytest.raises(ValueError, match="runtime fingerprint drift"):
        validate_runtime_provenance(value, expected_runtime="f" * 64)
    with pytest.raises(ValueError, match="evaluator fingerprint drift"):
        validate_runtime_provenance(value, expected_evaluator="e" * 64)


def test_runtime_provenance_accepts_exact_bound_identity() -> None:
    value = _provenance()

    validate_runtime_provenance(
        value,
        expected_runtime=value["runtime_fingerprint"],
        expected_evaluator=value["evaluator_fingerprint"],
    )


def test_target_runtime_rejects_missing_nvidia_metadata_before_probe_objectives() -> None:
    value = {
        "jax": {
            "default_backend": "gpu",
            "devices": [{"device_kind": "NVIDIA A100-SXM4-80GB"}],
        },
        "packages": {name: {"version": probe.REQUIRED_VERSIONS.get(name, "recorded")} for name in PACKAGES},
        "nvidia_smi": None,
    }

    with pytest.raises(RuntimeError, match="nvidia-smi provenance"):
        probe._require_target_runtime(value)


def test_runtime_fingerprint_covers_the_pinned_jax_cuda_dependency_closure() -> None:
    required = {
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
        "ml_dtypes",
        "opt_einsum",
        "absl-py",
        "jaxtyping",
        "wadler_lindig",
    }

    assert required <= set(PACKAGES)


def test_runtime_fingerprint_covers_determinism_and_timing_cuda_environment() -> None:
    assert {
        "CUBLAS_WORKSPACE_CONFIG",
        "CUDA_LAUNCH_BLOCKING",
        "CUDA_MODULE_LOADING",
    } <= set(ENVIRONMENT_KEYS)


def test_remote_setup_explicitly_requests_both_evaluator_distributions() -> None:
    assert "dfbench==0.3.3" in SETUP_PACKAGES
    assert "differometor==0.0.5" in SETUP_PACKAGES


def test_local_evaluator_matches_the_preregistered_remote_baseline() -> None:
    value = collect_runtime_provenance()

    assert value["evaluator_fingerprint"] == probe.protocol.EXPECTED_EVALUATOR_FINGERPRINT
    assert value["evaluator_sources"] == probe.protocol.EXPECTED_EVALUATOR_SOURCES
    assert {
        name: value["packages"][name] for name in probe.protocol.EXPECTED_EVALUATOR_PACKAGES
    } == probe.protocol.EXPECTED_EVALUATOR_PACKAGES
    assert {"jax", "jaxlib", "dfbench", "differometor"} <= set(value["resolved_distributions"])

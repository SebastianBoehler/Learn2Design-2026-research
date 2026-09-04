"""Scientific runtime compatibility for EXP-082."""

from __future__ import annotations

from lab.campaigns.runtime_provenance import validate_runtime_provenance

from . import protocol


def validate_execution_runtime(runtime: dict) -> None:
    validate_runtime_provenance(runtime, expected_evaluator=protocol.EXPECTED_EVALUATOR)
    jax_row = runtime.get("jax", {})
    devices = jax_row.get("devices", [])
    if (
        jax_row.get("default_backend") != "gpu"
        or len(devices) != 1
        or devices[0].get("device_kind") != protocol.EXPECTED_DEVICE_KIND
    ):
        raise RuntimeError("EXP-082 requires one A100-PCIE-40GB GPU")

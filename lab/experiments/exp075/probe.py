"""Zero-evaluation target-runtime and task-identity probe for EXP-075."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import traceback

import numpy as np

from lab.campaigns.runtime_provenance import (
    PACKAGES,
    collect_runtime_provenance,
    validate_runtime_provenance,
)
from lab.experiments.exp072.runner import (
    _base_hash,
    _initial_params,
    _objective,
    write_json_durable,
)

from . import protocol
from .identity import require_source

REQUIRED_VERSIONS = {
    "dfbench": "0.3.3",
    "differometor": "0.0.5",
    "jax": "0.9.0.1",
    "jaxlib": "0.9.0.1",
    "jax-cuda12-plugin": "0.9.0.1",
    "jax-cuda12-pjrt": "0.9.0.1",
    "optax": "0.2.8",
    "numpy": "2.4.6",
    "h5py": "3.16.0",
}


def _fork_hash(value) -> str:
    return hashlib.sha256(np.ascontiguousarray(value, dtype=np.float64).tobytes()).hexdigest()


def _require_target_runtime(provenance: dict) -> None:
    if provenance["jax"]["default_backend"] != "gpu":
        raise RuntimeError("EXP-075 probe requires the GPU backend")
    if len(provenance["jax"]["devices"]) != 1:
        raise RuntimeError("EXP-075 probe requires exactly one visible device")
    device = provenance["jax"]["devices"][0]
    if device["device_kind"] != "NVIDIA A100-SXM4-80GB":
        raise RuntimeError(f"EXP-075 probe got the wrong GPU: {device}")
    missing = [name for name in PACKAGES if not isinstance(provenance["packages"].get(name), dict)]
    if missing:
        raise RuntimeError(f"runtime package provenance is incomplete: {missing}")
    smi = provenance.get("nvidia_smi")
    lines = smi.splitlines() if isinstance(smi, str) else []
    fields = [field.strip() for field in lines[0].split(",")] if len(lines) == 1 else []
    if len(fields) != 6 or fields[0] != "NVIDIA A100-SXM4-80GB" or not all(fields[1:]):
        raise RuntimeError("complete single-GPU nvidia-smi provenance is required")
    for package, version in REQUIRED_VERSIONS.items():
        if provenance["packages"][package].get("version") != version:
            raise RuntimeError(f"package version mismatch: {package}")


def run(output: Path) -> dict:
    source = require_source()
    provenance = collect_runtime_provenance()
    validate_runtime_provenance(
        provenance,
        expected_evaluator=protocol.EXPECTED_EVALUATOR_FINGERPRINT,
    )
    if provenance["evaluator_sources"] != protocol.EXPECTED_EVALUATOR_SOURCES:
        raise RuntimeError("preregistered evaluator source identity mismatch")
    if {
        name: provenance["packages"].get(name) for name in protocol.EXPECTED_EVALUATOR_PACKAGES
    } != protocol.EXPECTED_EVALUATOR_PACKAGES:
        raise RuntimeError("preregistered evaluator package identity mismatch")
    _require_target_runtime(provenance)

    task_identities = []
    for topology_seed in protocol.TOPOLOGY_SEEDS:
        objective = _objective(topology_seed, protocol.BUDGET_SECONDS)
        base_hash = _base_hash(objective)
        for optimizer_seed in protocol.OPTIMIZER_SEEDS:
            initial = _initial_params(objective, optimizer_seed)
            task_identities.append(
                {
                    "topology_seed": topology_seed,
                    "optimizer_seed": optimizer_seed,
                    "base_hash": base_hash,
                    "fork_state_fingerprint": _fork_hash(initial),
                    "initial_shape": list(initial.shape),
                    "initial_dtype": str(initial.dtype),
                    "preclock_eval_count": int(objective.eval_count),
                }
            )
    if any(identity["preclock_eval_count"] != 0 for identity in task_identities):
        raise RuntimeError("zero-evaluation task identity probe evaluated the Objective")
    row = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "success",
        "campaign_source_fingerprint": source,
        "scientific_source_fingerprint": protocol.SCIENTIFIC_SOURCE,
        "objective_evaluations": 0,
        "runtime_fingerprint": provenance["runtime_fingerprint"],
        "evaluator_fingerprint": provenance["evaluator_fingerprint"],
        "runtime_provenance": provenance,
        "task_identities": task_identities,
    }
    write_json_durable(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    try:
        result = run(output)
    except BaseException as error:
        write_json_durable(
            output,
            {
                "schema_version": 1,
                "experiment": protocol.EXPERIMENT,
                "status": "failed",
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
            },
        )
        raise
    print(result["runtime_fingerprint"], flush=True)


if __name__ == "__main__":
    main()

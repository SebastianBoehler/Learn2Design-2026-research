"""Zero-evaluation target-runtime and task-identity probe for EXP-076."""

from __future__ import annotations

import argparse
from pathlib import Path
import traceback

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance_v2 import (
    collect_runtime_provenance_v2,
    validate_runtime_provenance_v2,
)

from . import protocol
from .authority import (
    EXPECTED_EVALUATOR_FINGERPRINT,
    EXPECTED_EVALUATOR_PACKAGES,
    EXPECTED_EVALUATOR_SOURCES,
    verify_local_authorities,
)
from .benchmark import task_identity
from .identity import require_source

REQUIRED_VERSIONS = {
    "dfbench": "0.3.3",
    "differometor": "0.0.5",
    "jax": "0.9.0.1",
    "jaxlib": "0.9.0.1",
    "jax-cuda13-plugin": "0.9.0.1",
    "jax-cuda13-pjrt": "0.9.0.1",
    "optax": "0.2.8",
    "numpy": "2.4.6",
    "h5py": "3.16.0",
}


def _require_versions(provenance: dict) -> None:
    for package, version in REQUIRED_VERSIONS.items():
        row = provenance["packages"].get(package)
        if not isinstance(row, dict) or row.get("version") != version:
            raise RuntimeError(f"runtime package version mismatch: {package}")


def run(output: Path) -> dict:
    source = require_source()
    authority = verify_local_authorities()
    provenance = collect_runtime_provenance_v2()
    host_report = validate_runtime_provenance_v2(
        provenance,
        expected_evaluator=EXPECTED_EVALUATOR_FINGERPRINT,
    )
    if provenance["evaluator_sources"] != EXPECTED_EVALUATOR_SOURCES:
        raise RuntimeError("preregistered evaluator source identity mismatch")
    packages = {name: provenance["packages"].get(name) for name in EXPECTED_EVALUATOR_PACKAGES}
    if packages != EXPECTED_EVALUATOR_PACKAGES:
        raise RuntimeError("preregistered evaluator package identity mismatch")
    _require_versions(provenance)
    identities = [
        task_identity(topology, optimizer, protocol.BUDGET_SECONDS)
        for topology, optimizer, _replicate in protocol.PRIMARY_STATES
    ]
    if any(row["preclock_eval_count"] != 0 for row in identities):
        raise RuntimeError("zero-evaluation probe evaluated an Objective")
    row = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "success",
        "campaign_source_fingerprint": source,
        "scientific_authority": authority,
        "objective_evaluations": 0,
        "runtime_fingerprint": provenance["runtime_fingerprint"],
        "evaluator_fingerprint": provenance["evaluator_fingerprint"],
        "runtime_provenance": provenance,
        "runtime_host_match": host_report,
        "task_identities": identities,
        "advertised_organizer_host_fields_match": host_report["advertised_organizer_host_fields_match"],
        "exact_organizer_runtime_proven": False,
    }
    write_json_durable(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    output = parser.parse_args().output
    try:
        run(output)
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


if __name__ == "__main__":
    main()

"""Zero-Objective-evaluation runtime and task probe for EXP-082."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

from . import protocol
from .common import array_hash, base_hash, initial_params, make_objective
from .identity import require_source
from .runtime import validate_execution_runtime


def _identity(topology: int, optimizer_seed: int) -> dict:
    objective = make_objective(topology, optimizer_seed, 1, "exp082-zero-evaluation-probe")
    initial = initial_params(objective)
    if int(objective.eval_count) != 0:
        raise RuntimeError("EXP-082 probe performed an Objective evaluation")
    return {
        "topology_seed": topology,
        "optimizer_seed": optimizer_seed,
        "base_hash": base_hash(objective),
        "initial_params_sha256": array_hash(initial),
    }


def probe(source: str, output: Path) -> dict:
    source = require_source(source)
    runtime = collect_runtime_provenance()
    validate_execution_runtime(runtime)
    tasks = {(topology, seed) for topology, seed, _ in protocol.short_matrix()}
    tasks.update(protocol.full_matrix())
    identities = [_identity(topology, seed) for topology, seed in sorted(tasks)]
    row = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "stage": "zero-evaluation-probe",
        "status": "success",
        "objective_evaluations": 0,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "evaluator_fingerprint": protocol.EXPECTED_EVALUATOR,
        "runtime_fingerprint": runtime["runtime_fingerprint"],
        "runtime_provenance": runtime,
        "task_identities": identities,
        "submission_mutation_authorized": False,
    }
    write_json_durable(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", type=Path, required=True)
    row = probe(**vars(parser.parse_args()))
    print(json.dumps({"status": row["status"], "objective_evaluations": 0}, sort_keys=True))


if __name__ == "__main__":
    main()

"""Zero-Objective-evaluation runtime and fork probe for EXP-081."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from lab.campaigns.durable_json import write_json_durable
from lab.campaigns.runtime_provenance import collect_runtime_provenance

from . import protocol
from .identity import require_source
from .shared import objective_identity, validate_execution_runtime


def probe(source: str, output: Path) -> dict:
    source = require_source(source)
    runtime = collect_runtime_provenance()
    validate_execution_runtime(runtime)
    objective, _, base, fork = objective_identity()
    if int(objective.eval_count) != 0:
        raise RuntimeError("EXP-081 probe must perform zero Objective evaluations")
    if base != protocol.EXPECTED_BASE_HASH or fork != protocol.EXPECTED_FORK_STATE:
        raise RuntimeError("EXP-081 historical base or initial-state identity drift")
    row = {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "success",
        "objective_evaluations": 0,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "runtime_fingerprint": runtime["runtime_fingerprint"],
        "evaluator_fingerprint": runtime["evaluator_fingerprint"],
        "base_hash": base,
        "fork_state_fingerprint": fork,
        "runtime_provenance": runtime,
        "task_ids": [protocol.task_id(replicate) for replicate in protocol.REPLICATES],
        "decision": protocol.DECISION,
        "performance_promotion_authorized": False,
        "submission_mutation_authorized": False,
    }
    write_json_durable(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source", required=True)
    row = probe(**vars(parser.parse_args()))
    print(json.dumps({"status": row["status"], "objective_evaluations": 0}, sort_keys=True))


if __name__ == "__main__":
    main()

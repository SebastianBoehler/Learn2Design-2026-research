"""Validate one canonical EXP-049 raw result against frozen source."""

from __future__ import annotations

import argparse

from dependency_loader import add_exp046_dependencies

add_exp046_dependencies()

from evidence_validation import load_json_strict
from protocol import ARMS, OPTIMIZER_SEED, SECONDS, TOPOLOGY_SEEDS
from runner import (
    CANONICAL_RESULTS_ROOT,
    frozen_source_fingerprint,
    output_path,
    require_expected_fingerprint,
)
from strict_schema import strict_failure_schema, strict_success_schema
from timing_validation import validate_result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, choices=TOPOLOGY_SEEDS, required=True)
    parser.add_argument("--arm", choices=ARMS, required=True)
    parser.add_argument("--permit-failed", action="store_true")
    args = parser.parse_args()
    path = output_path(CANONICAL_RESULTS_ROOT, args.topology_seed, OPTIMIZER_SEED, args.arm)
    require_expected_fingerprint()
    row = load_json_strict(path)
    if row.get("status") == "failed" and args.permit_failed:
        if not strict_failure_schema(row):
            raise RuntimeError("failed result violates strict EXP-049 schema")
        expected = {
            "topology_seed": args.topology_seed,
            "optimizer_seed": OPTIMIZER_SEED,
            "arm": args.arm,
            "budget_seconds": SECONDS,
            "campaign_source_fingerprint": frozen_source_fingerprint(),
            "expected_source_fingerprint": frozen_source_fingerprint(),
        }
        if any(row.get(key) != value for key, value in expected.items()):
            raise RuntimeError("failed result identity differs from frozen task")
    else:
        if not strict_success_schema(row):
            raise RuntimeError("success result violates strict EXP-049 schema")
        validate_result(
            row,
            topology_seed=args.topology_seed,
            arm=args.arm,
            expected=frozen_source_fingerprint(),
        )
    print(path)


if __name__ == "__main__":
    main()

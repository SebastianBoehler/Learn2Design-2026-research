"""Build the deterministic, zero-evaluation EXP-067 policy preregistration."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from .evidence import load_exp065_evidence, required_source_paths
from .policy import choose_action
from .protocol import ARCHIVE_RESET, EXPERIMENT, ROLE_PRIOR_RESCUE


def build_preregistration(repo_root: Path) -> dict[str, object]:
    """Return the frozen policy hypothesis derived from validated EXP-065 rows."""
    root = Path(repo_root).resolve()
    evidence = load_exp065_evidence(root)
    rows = [_scored_row(row) for row in evidence["rows"]]
    return {
        "schema_version": 1,
        "experiment": EXPERIMENT,
        "timestamp_policy": "deterministic-no-wall-clock-field",
        "objective_evaluations": 0,
        "source_evidence": {
            "source_experiment": evidence["source_experiment"],
            "source_fingerprint": evidence["source_fingerprint"],
            "input_file_sha256": _source_file_hashes(root),
        },
        "allowed_input_features": ["raw_gradient_update_cosine"],
        "prohibited_inputs": [
            "topology_seed",
            "future_loss",
            "future_feasibility",
            "post_action_value",
        ],
        "sign_conventions": {
            "raw_gradient_update_cosine": (
                "c_raw = cos(last_evaluated_gradient, last_optimizer_update); "
                "positive is ascent-like"
            ),
            "teaching_descent_alignment": "a_descent = -c_raw; positive is descent-aligned",
            "geometry_timing": "last evaluated gradient/update leading into the saved fork",
        },
        "actions": {
            "primary": ROLE_PRIOR_RESCUE,
            "fallback": ARCHIVE_RESET,
            "rescue_availability_required": True,
        },
        "decision_rule": (
            "if c_raw is finite and c_raw > 0 and role-prior-rescue is available: "
            "choose role-prior-rescue; else choose archive-reset"
        ),
        "development_rows": rows,
        "development_score": _development_score(rows),
        "tie_and_feasibility_caveat": {
            "scoring": "development ties are attributed to archive-reset for conservative accounting",
            "topology_177": (
                "374 feasible prefix evaluations; both tails retained the inherited prefix archive; "
                "archive tail produced 1/955 feasible evaluations; rescue produced 0/952"
            ),
        },
        "generalization_unit": "topology",
        "posthoc_status": "posthoc-unvalidated-hypothesis",
        "promotion_authorized": False,
        "data_volume_gates": {
            "do_not_fit_selector": {
                "if_primary_topology_labels_below": 20,
                "or_wins_for_either_action_below": 5,
            },
            "one_feature_model_eligibility": {
                "minimum_primary_topology_labels": 20,
                "minimum_wins_per_action": 5,
                "permitted_models": ["one-feature threshold", "shrinkage model"],
                "required_validation": "nested leave-one-topology-out",
            },
            "xgboost_challenger_eligibility": {
                "approximate_independent_topology_groups": 100,
                "model": "shallow XGBoost challenger",
                "required_validation": "topology-level splits",
            },
        },
        "fresh_topology_falsification_contract": {
            "rule_revision_before_test": "forbidden",
            "topologies": "new and held out from EXP-065",
            "counterfactuals": "retain paired action outcomes for scientific scoring",
            "separate_human_decisions": [
                "resource choice",
                "fresh seeds",
                "wall time",
                "launch authorization",
            ],
        },
    }


def write_preregistration(repo_root: Path, output: Path) -> None:
    """Write the canonical preregistration JSON atomically."""
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(
        build_preregistration(repo_root),
        allow_nan=False,
        indent=2,
        sort_keys=True,
    ) + "\n"
    temporary = destination.with_name(f".{destination.name}.{os.getpid()}.tmp")
    try:
        temporary.write_text(payload, encoding="utf-8")
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def _scored_row(row: dict[str, object]) -> dict[str, object]:
    encoded = json.dumps(row, allow_nan=False, separators=(",", ":"), sort_keys=True).encode()
    label = ARCHIVE_RESET if row["development_label"] == "tie" else row["development_label"]
    action = choose_action(row["raw_gradient_update_cosine"])
    return {
        **row,
        "input_row_sha256": hashlib.sha256(encoded).hexdigest(),
        "policy_action": action,
        "conservative_label": label,
        "policy_correct_or_conservative_tie": action == label,
    }


def _source_file_hashes(root: Path) -> list[dict[str, str]]:
    return [
        {
            "path": path.relative_to(root).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for path in required_source_paths(root)
    ]


def _development_score(rows: list[dict[str, object]]) -> dict[str, int]:
    correct = sum(row["policy_correct_or_conservative_tie"] for row in rows)
    return {"correct_or_conservative_tie": correct, "topology_count": len(rows)}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    write_preregistration(args.repo_root, args.output)


if __name__ == "__main__":
    main()

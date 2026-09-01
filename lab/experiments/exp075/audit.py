"""Zero-evaluation audit of the topology-319 control divergence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from lab.experiments.exp072.identity import require_source as require_source072
from lab.experiments.exp074.identity import require_source as require_source074

from .identity import ROOT
from .protocol import CONTROL, SCIENTIFIC_SOURCE

EXP074_SOURCE = "620953ff35f77fb2c973a048b1c7df03c636d5694ecaa2cc450bed44819a47e1"
EXP072_ROW_SHA256 = "a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef"
EXP074R_ROW_SHA256 = "f83b483a68bc0e721f4a252d8643491572dd0fe9a02de14c1657be51589d28b5"
EXP072_ROW = ROOT / (
    "run_data/exp072_parallel_adam/results/topology319/optimizer72101/" "arm-submission48-archive20-archive60.json"
)
EXP074R_ROW = ROOT / (
    "run_data/exp074_detached_recovery/results/topology319/optimizer72101/" "arm-submission48-archive20-archive60.json"
)
FRESH_TOPOLOGY_PATTERN = re.compile(rb'"topology_seed"\s*:\s*(320|321|322)\b')


def _read_exact(path: Path, expected_sha256: str) -> dict:
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected_sha256:
        raise RuntimeError(f"frozen evidence hash mismatch: {path}")
    value = json.loads(payload)
    if not isinstance(value, dict):
        raise TypeError(f"frozen evidence must be a JSON object: {path}")
    return value


def _prior_fresh_topology_rows() -> list[str]:
    matches = []
    roots = (ROOT / "run_data", ROOT / ".weco", ROOT / "research_artifact/catalog")
    exp075_root = ROOT / "run_data/exp075_replicated_parallel8"
    for root in roots:
        for path in sorted(root.rglob("*.json")):
            if path.is_relative_to(exp075_root):
                continue
            if "results" not in path.parts:
                continue
            if FRESH_TOPOLOGY_PATTERN.search(path.read_bytes()):
                matches.append(str(path.relative_to(ROOT)))
    return matches


def audit_control_divergence() -> dict:
    require_source072(SCIENTIFIC_SOURCE)
    require_source074(EXP074_SOURCE)
    earlier = _read_exact(EXP072_ROW, EXP072_ROW_SHA256)
    matched = _read_exact(EXP074R_ROW, EXP074R_ROW_SHA256)
    identity_fields = (
        "topology_seed",
        "optimizer_seed",
        "arm",
        "budget_seconds",
        "base_hash",
        "fork_state_fingerprint",
        "preclock_eval_count",
    )
    differences = {
        field: [earlier.get(field), matched.get(field)]
        for field in identity_fields
        if earlier.get(field) != matched.get(field)
    }
    source_match = (
        earlier.get("campaign_source_fingerprint") == SCIENTIFIC_SOURCE
        and matched.get("scientific_source_fingerprint") == SCIENTIFIC_SOURCE
    )
    if differences or not source_match or earlier.get("arm") != CONTROL:
        raise RuntimeError("recorded scientific identity mismatch blocks EXP-075")
    prior_topology_rows = _prior_fresh_topology_rows()
    if prior_topology_rows:
        raise RuntimeError(f"EXP-075 topologies are not untouched: {prior_topology_rows}")
    curves = {
        fraction: matched["feasible_loss_curve"][fraction] - earlier["feasible_loss_curve"][fraction]
        for fraction in earlier["feasible_loss_curve"]
    }
    return {
        "schema_version": 1,
        "audit": "topology319-control-divergence",
        "status": "passed_no_recorded_identity_mismatch_with_runtime_uncertainty",
        "objective_evaluations": 0,
        "source_identity_match": True,
        "task_identity_match": True,
        "base_identity_match": True,
        "initial_state_identity_match": True,
        "rng_explanation_supported": False,
        "runtime_provenance_complete": False,
        "evaluator_binary_identity_proven": False,
        "launch_blocking_identity_mismatch": False,
        "fresh_topology_recorded_prior_rows": prior_topology_rows,
        "earlier_row_sha256": EXP072_ROW_SHA256,
        "matched_row_sha256": EXP074R_ROW_SHA256,
        "earlier_best_feasible_loss": earlier["best_feasible_loss"],
        "matched_best_feasible_loss": matched["best_feasible_loss"],
        "loss_difference": matched["best_feasible_loss"] - earlier["best_feasible_loss"],
        "evaluation_count_difference": matched["eval_count"] - earlier["eval_count"],
        "whole_optimize_wall_seconds_difference": matched["wall_seconds"] - earlier["wall_seconds"],
        "checkpoint_loss_differences": curves,
        "proven_conclusion": (
            "scientific source, task, topology/base, initial state, and explicit RNG paths match; "
            "the numerical cause is not recoverable from preserved provenance"
        ),
        "plausible_not_proven": [
            "wall-clock reset iteration drift and different incumbent reanchors",
            "compilation/cache/order effects interacting with asynchronous GPU dispatch",
            "unbound driver, CUDA, solver, XLA, or GPU numerical-path variability",
        ],
        "missing_provenance": [
            "remote evaluator and installed-package content hashes",
            "image digest, driver, CUDA/JAX plugin, GPU UUID, and XLA environment",
            "per-evaluation trajectory and reset evaluation/state fingerprints",
        ],
    }

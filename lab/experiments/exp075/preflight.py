"""Local identity, cost, and live-resource preflight for EXP-075."""

from __future__ import annotations

from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from lab.campaigns.runtime_provenance import (
    collect_runtime_provenance,
    validate_runtime_provenance,
)

from . import protocol
from .audit import audit_control_divergence
from .execution import RUN_ROOT
from .identity import ROOT, require_source
from .ledger import sha256, write_json
from .provider import live_gate
from .resource import (
    GPU_ID,
    GPU_RATE,
    IMAGE,
    MAXIMUM_COST,
    POD_NAME,
    POD_WINDOW_SECONDS,
    maximum_campaign_cost,
)

CAMPAIGN = RUN_ROOT / "campaign.json"
AUDIT = RUN_ROOT / "control_divergence_audit.json"
GATE = RUN_ROOT / "gate_summary.json"
PREREGISTRATION = ROOT / "lab/experiments/exp075/preregistration.md"


def require_local_evaluator_baseline() -> dict[str, object]:
    provenance = collect_runtime_provenance()
    validate_runtime_provenance(
        provenance,
        expected_evaluator=protocol.EXPECTED_EVALUATOR_FINGERPRINT,
    )
    packages = {name: provenance["packages"].get(name) for name in protocol.EXPECTED_EVALUATOR_PACKAGES}
    if packages != protocol.EXPECTED_EVALUATOR_PACKAGES:
        raise RuntimeError("local evaluator package identity differs from preregistration")
    if provenance["evaluator_sources"] != protocol.EXPECTED_EVALUATOR_SOURCES:
        raise RuntimeError("local evaluator source identity differs from preregistration")
    return {
        "objective_evaluations": 0,
        "evaluator_fingerprint": provenance["evaluator_fingerprint"],
        "packages": packages,
        "sources": provenance["evaluator_sources"],
    }


def _task_dict(task: tuple[int, int, int, str]) -> dict[str, object]:
    topology_seed, optimizer_seed, replicate, arm = task
    return {
        "task_id": protocol.task_id(*task),
        "topology_seed": topology_seed,
        "optimizer_seed": optimizer_seed,
        "replicate": replicate,
        "arm": arm,
        "budget_seconds": protocol.BUDGET_SECONDS,
    }


def build_campaign(source: str, audit: dict, gate: dict) -> dict[str, object]:
    if audit.get("launch_blocking_identity_mismatch") is not False:
        raise RuntimeError("historical identity audit did not pass")
    if float(gate["maximum_campaign_cost"]) > MAXIMUM_COST:
        raise RuntimeError("live resource gate exceeds approved campaign cap")
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "local_preflight_passed",
        "campaign_source_fingerprint": source,
        "scientific_source_fingerprint": protocol.SCIENTIFIC_SOURCE,
        "preregistration_sha256": sha256(PREREGISTRATION),
        "control_divergence_audit_sha256": sha256(AUDIT),
        "historical_identity_gate": audit["status"],
        "task_matrix": [_task_dict(task) for task in protocol.ordered_tasks()],
        "result_manifest": {},
        "resource": {"pod_id": None, "pod_name": None},
        "live_gate": gate,
        "planned_resource": {
            "pod_name": POD_NAME,
            "gpu_id": GPU_ID,
            "gpu_rate": GPU_RATE,
            "image": IMAGE,
            "provider_window_seconds": POD_WINDOW_SECONDS,
            "maximum_campaign_cost": maximum_campaign_cost(),
            "approved_cost_cap": MAXIMUM_COST,
            "provider_termination_required": True,
        },
        "local_packages": {
            name: version(name) for name in ("dfbench", "differometor", "jax", "jaxlib", "optax", "numpy")
        },
        "codabench_mutation_authorized": False,
        "submission_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "latenttrace_mutation_authorized": False,
        "four_hour_launch_authorized": False,
        "population_scaling_authorized": False,
    }


def preflight(path: Path = CAMPAIGN) -> dict:
    if path.exists() or AUDIT.exists():
        raise RuntimeError("EXP-075 preflight outputs already exist")
    source = require_source()
    evaluator = require_local_evaluator_baseline()
    audit = audit_control_divergence()
    write_json(AUDIT, audit)
    gate = live_gate()
    campaign = build_campaign(source, audit, gate) | {
        "local_evaluator_baseline": evaluator,
        "preflight_at": datetime.now(UTC).isoformat(),
    }
    write_json(path, campaign)
    return campaign

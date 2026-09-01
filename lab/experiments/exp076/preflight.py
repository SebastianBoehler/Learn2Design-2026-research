"""Local authority, evaluator, protocol, cost, and resource preflight."""

from __future__ import annotations

from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance

from . import protocol
from .audit import run_audit
from .authority import (
    EXPECTED_EVALUATOR_FINGERPRINT,
    EXPECTED_EVALUATOR_PACKAGES,
    EXPECTED_EVALUATOR_SOURCES,
)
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
AUDIT = RUN_ROOT / "authority_audit.json"
STAGE_A_GATE = RUN_ROOT / "stage_a_gate.json"
STAGE_B_GATE = RUN_ROOT / "stage_b_gate.json"
PREREGISTRATION = ROOT / "lab/experiments/exp076/preregistration.md"


def require_local_evaluator() -> dict[str, object]:
    provenance = collect_runtime_provenance()
    validate_runtime_provenance(provenance, expected_evaluator=EXPECTED_EVALUATOR_FINGERPRINT)
    packages = {name: provenance["packages"].get(name) for name in EXPECTED_EVALUATOR_PACKAGES}
    if packages != EXPECTED_EVALUATOR_PACKAGES:
        raise RuntimeError("local evaluator package identity differs from preregistration")
    if provenance["evaluator_sources"] != EXPECTED_EVALUATOR_SOURCES:
        raise RuntimeError("local evaluator source identity differs from preregistration")
    return {
        "objective_evaluations": 0,
        "evaluator_fingerprint": provenance["evaluator_fingerprint"],
        "packages": packages,
        "sources": provenance["evaluator_sources"],
    }


def _task(task: tuple[int, int, int, str, int]) -> dict[str, object]:
    topology, optimizer, replicate, arm, population = task
    return {
        "task_id": protocol.task_id(*task),
        "topology_seed": topology,
        "optimizer_seed": optimizer,
        "replicate": replicate,
        "arm": arm,
        "population_size": population,
        "budget_seconds": protocol.BUDGET_SECONDS,
    }


def build_campaign(source: str, audit: dict, gate: dict, evaluator: dict) -> dict[str, object]:
    if audit.get("launch_blocking_identity_mismatch") is not False:
        raise RuntimeError("authority audit did not pass")
    if float(gate["total_exposure"]) > MAXIMUM_COST:
        raise RuntimeError("live resource gate exceeds the approved campaign cap")
    stage_a = protocol.ordered_stage_a_tasks()
    stage_b_templates = {
        arm: [_task(task) for task in protocol.ordered_stage_b_tasks(arm)]
        for arm in (protocol.NAADAM, protocol.RESET_NAADAM)
    }
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "status": "local_preflight_passed",
        "campaign_source_fingerprint": source,
        "preregistration_sha256": sha256(PREREGISTRATION),
        "authority_audit_sha256": sha256(AUDIT),
        "stage_a_tasks": [_task(task) for task in stage_a],
        "conditional_stage_b_templates": stage_b_templates,
        "result_manifest": {},
        "failure_artifact_manifest": {},
        "resource": {"pod_id": None, "pod_name": None},
        "local_evaluator": evaluator,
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
        "maximum_scored_seconds": 12 * protocol.BUDGET_SECONDS,
        "local_packages": {
            name: version(name) for name in ("dfbench", "differometor", "jax", "jaxlib", "optax", "numpy")
        },
        "codabench_mutation_authorized": False,
        "submission_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "latenttrace_mutation_authorized": False,
        "four_hour_launch_authorized": False,
        "p16_p32_authorized": False,
    }


def preflight(path: Path = CAMPAIGN) -> dict:
    if path.exists() or AUDIT.exists():
        raise RuntimeError("EXP-076 preflight outputs already exist")
    source = require_source()
    evaluator = require_local_evaluator()
    audit = run_audit()
    gate = live_gate()
    write_json(AUDIT, audit)
    campaign = build_campaign(source, audit, gate, evaluator) | {"preflight_at": datetime.now(UTC).isoformat()}
    write_json(path, campaign)
    return campaign

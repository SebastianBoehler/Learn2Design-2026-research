"""Local authority, retry identity, evaluator, and paid-resource preflight."""

from datetime import UTC, datetime
from importlib.metadata import version

from lab.campaigns.runtime_provenance import collect_runtime_provenance, validate_runtime_provenance

from . import audit, protocol, provider
from .authority import (
    EXPECTED_EVALUATOR_FINGERPRINT,
    EXPECTED_EVALUATOR_PACKAGES,
    EXPECTED_EVALUATOR_SOURCES,
)
from .identity import require_frozen_source, require_retry_source
from .ledger import sha256, write_json
from .paths import RUN_ROOT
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
PREREGISTRATION = RUN_ROOT.parents[1] / "lab/experiments/exp076r/preregistration.md"


def require_local_evaluator() -> dict[str, object]:
    provenance = collect_runtime_provenance()
    validate_runtime_provenance(provenance, expected_evaluator=EXPECTED_EVALUATOR_FINGERPRINT)
    packages = {name: provenance["packages"].get(name) for name in EXPECTED_EVALUATOR_PACKAGES}
    if packages != EXPECTED_EVALUATOR_PACKAGES:
        raise RuntimeError("local evaluator package identity differs from preregistration")
    if provenance["evaluator_sources"] != EXPECTED_EVALUATOR_SOURCES:
        raise RuntimeError("local evaluator source identity differs from preregistration")
    return {"objective_evaluations": 0, "evaluator_fingerprint": provenance["evaluator_fingerprint"],
            "packages": packages, "sources": provenance["evaluator_sources"]}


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


def build_campaign(scientific_source: str, retry_source: str, audit: dict,
                   gate: dict, evaluator: dict) -> dict[str, object]:
    if audit.get("launch_blocking_identity_mismatch") is not False:
        raise RuntimeError("authority audit did not pass")
    if float(gate["total_exposure"]) > MAXIMUM_COST:
        raise RuntimeError("live resource gate exceeds the approved campaign cap")
    stage_b = {
        arm: [_task(task) for task in protocol.ordered_stage_b_tasks(arm)]
        for arm in (protocol.NAADAM, protocol.RESET_NAADAM)
    }
    return {
        "schema_version": 1,
        "experiment": "EXP-076R-infrastructure-retry",
        "status": "local_preflight_passed",
        "campaign_source_fingerprint": scientific_source,
        "retry_source_fingerprint": retry_source,
        "preregistration_sha256": sha256(PREREGISTRATION),
        "authority_audit_sha256": sha256(AUDIT),
        "stage_a_tasks": [_task(task) for task in protocol.ordered_stage_a_tasks()],
        "conditional_stage_b_templates": stage_b,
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
            "target_python": "3.11",
        },
        "maximum_scored_seconds": 12 * protocol.BUDGET_SECONDS,
        "local_packages": {
            name: version(name)
            for name in ("dfbench", "differometor", "jax", "jaxlib", "optax", "numpy")
        },
        "codabench_mutation_authorized": False,
        "submission_mutation_authorized": False,
        "wandb_mutation_authorized": False,
        "latenttrace_mutation_authorized": False,
        "four_hour_launch_authorized": False,
        "p16_p32_authorized": False,
        "automatic_scientific_relaunch_authorized": False,
    }


def preflight() -> dict:
    if CAMPAIGN.exists() or AUDIT.exists():
        raise RuntimeError("EXP-076R preflight outputs already exist")
    scientific_source = require_frozen_source()
    retry_source = require_retry_source()
    evaluator = require_local_evaluator()
    authority_audit = audit.run_audit()
    gate = provider.live_gate()
    write_json(AUDIT, authority_audit)
    campaign = build_campaign(scientific_source, retry_source, authority_audit, gate, evaluator)
    campaign["preflight_at"] = datetime.now(UTC).isoformat()
    write_json(CAMPAIGN, campaign)
    return campaign

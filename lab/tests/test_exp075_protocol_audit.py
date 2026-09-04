from __future__ import annotations

from pathlib import Path

import pytest

from lab.campaigns.runtime_provenance import canonical_fingerprint
from lab.experiments.exp075 import preflight as exp_preflight
from lab.experiments.exp075 import protocol
from lab.experiments.exp075 import audit as exp_audit
from lab.experiments.exp075.audit import audit_control_divergence


def test_matrix_has_six_counterbalanced_pairs_and_one_reversed_exact_repeat() -> None:
    tasks = protocol.ordered_tasks()

    assert len(tasks) == 14
    primary = [task for task in tasks if task[2] == protocol.PRIMARY_REPLICATE]
    assert len(primary) == 12
    primary_pairs = [primary[index : index + 2] for index in range(0, len(primary), 2)]
    assert sum(pair[0][3] == protocol.CONTROL for pair in primary_pairs) == 3
    assert sum(pair[0][3] == protocol.PARALLEL for pair in primary_pairs) == 3
    repeated = [task for task in tasks if task[2] == protocol.EXACT_REPEAT[2]]
    assert [task[3] for task in repeated] == list(
        reversed(protocol.pair_order(protocol.EXACT_REPEAT[0], protocol.EXACT_REPEAT[1]))
    )


def test_task_ids_bind_every_scientific_coordinate() -> None:
    ids = {
        protocol.task_id(topology_seed, optimizer_seed, replicate, arm)
        for topology_seed, optimizer_seed, replicate, arm in protocol.ordered_tasks()
    }

    assert len(ids) == 14
    assert all(task_id.startswith("exp075-t") for task_id in ids)


def test_historical_divergence_audit_passes_only_recorded_identity_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Isolate the prelaunch evidence horizon from later calibration campaigns.
    # The two exact historical rows retain their real paths and checksum checks.
    monkeypatch.setattr(exp_audit, "ROOT", tmp_path)
    result = audit_control_divergence()

    assert result["objective_evaluations"] == 0
    assert result["source_identity_match"] is True
    assert result["task_identity_match"] is True
    assert result["base_identity_match"] is True
    assert result["initial_state_identity_match"] is True
    assert result["rng_explanation_supported"] is False
    assert result["runtime_provenance_complete"] is False
    assert result["evaluator_binary_identity_proven"] is False
    assert result["launch_blocking_identity_mismatch"] is False
    assert result["fresh_topology_recorded_prior_rows"] == []
    assert result["loss_difference"] > 2.09
    assert result["checkpoint_loss_differences"]["0.10"] > 0.33


def test_preflight_rejects_local_evaluator_drift_before_live_provider_inspection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    packages = {"dfbench": {}, "differometor": {}}
    sources = {"dfbench": "a" * 64, "differometor": "b" * 64}
    evaluator = canonical_fingerprint({"packages": packages, "sources": sources})
    payload = {
        "schema": "learn2design.runtime-provenance.v1",
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
    }
    provenance = payload | {"runtime_fingerprint": canonical_fingerprint(payload)}
    audit_path = tmp_path / "audit.json"
    provider_inspected = False

    def inspect_provider() -> dict:
        nonlocal provider_inspected
        provider_inspected = True
        return {}

    monkeypatch.setattr(exp_preflight, "AUDIT", audit_path)
    monkeypatch.setattr(exp_preflight, "require_source", lambda: "c" * 64)
    monkeypatch.setattr(exp_preflight, "collect_runtime_provenance", lambda: provenance)
    monkeypatch.setattr(exp_preflight, "live_gate", inspect_provider)

    with pytest.raises(ValueError, match="evaluator fingerprint drift"):
        exp_preflight.preflight(tmp_path / "campaign.json")

    assert provider_inspected is False
    assert audit_path.exists() is False


def test_prelaunch_audit_rejects_prior_use_inside_its_evidence_horizon(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    prior = tmp_path / "run_data/prior/results/row.json"
    prior.parent.mkdir(parents=True)
    prior.write_text('{"topology_seed": 320}')
    monkeypatch.setattr(exp_audit, "ROOT", tmp_path)
    with pytest.raises(RuntimeError, match="not untouched"):
        audit_control_divergence()

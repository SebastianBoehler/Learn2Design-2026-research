from __future__ import annotations

from lab.campaigns.runtime_provenance import canonical_fingerprint
from lab.experiments.exp081 import protocol
from lab.experiments.exp081.analysis import summarize_rows


def _runtime(gpu_uuid: str) -> dict:
    sources = {"dfbench": "a" * 64, "differometor": "b" * 64}
    packages = {
        "dfbench": {"version": "0.3.3"},
        "differometor": {"version": "0.0.5"},
    }
    evaluator = canonical_fingerprint({"packages": packages, "sources": sources})
    payload = {
        "schema": "learn2design.runtime-provenance.v1",
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
        "process": {"python": "3.11.0"},
        "jax": {
            "default_backend": "gpu",
            "devices": [{"device_kind": protocol.EXPECTED_DEVICE_KIND}],
        },
        "environment": {},
        "nvidia_smi": f"{protocol.EXPECTED_DEVICE_KIND}, {gpu_uuid}",
    }
    return payload | {"runtime_fingerprint": canonical_fingerprint(payload)}


def _row(replicate: int, runtime: dict, source: str, probe_runtime: str) -> dict:
    loss = 1.0 + replicate
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": protocol.task_id(replicate),
        "topology_seed": protocol.TOPOLOGY_SEED,
        "optimizer_seed": protocol.OPTIMIZER_SEED,
        "replicate": replicate,
        "control": protocol.CONTROL,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "campaign_source_fingerprint": source,
        "control_source_sha256": protocol.CONTROL_SOURCE_SHA256,
        "probe_runtime_fingerprint": probe_runtime,
        "runtime_fingerprint": runtime["runtime_fingerprint"],
        "runtime_matches_probe": runtime["runtime_fingerprint"] == probe_runtime,
        "runtime_provenance": runtime,
        "evaluator_fingerprint": runtime["evaluator_fingerprint"],
        "base_hash": protocol.EXPECTED_BASE_HASH,
        "fork_state_fingerprint": protocol.EXPECTED_FORK_STATE,
        "status": "success",
        "strict_clock_ok": True,
        "entry_eval_count": 0,
        "eval_count": 1,
        "scored_seconds": 300.0,
        "best_feasible_loss": loss,
        "trace": [
            {
                "eval_count": 1,
                "elapsed_seconds": 300.0,
                "loss": loss,
                "feasible": True,
                "best_feasible_loss": loss,
            }
        ],
        "performance_promotion_authorized": False,
    }


def test_distinct_gpu_instances_are_recorded_without_aborting(monkeypatch) -> None:
    source = "c" * 64
    probe_runtime = _runtime("GPU-probe")
    monkeypatch.setattr(protocol, "EXPECTED_EVALUATOR", probe_runtime["evaluator_fingerprint"])
    probe = {
        "runtime_fingerprint": probe_runtime["runtime_fingerprint"],
        "evaluator_fingerprint": probe_runtime["evaluator_fingerprint"],
        "base_hash": protocol.EXPECTED_BASE_HASH,
        "fork_state_fingerprint": protocol.EXPECTED_FORK_STATE,
    }
    runtimes = [_runtime(f"GPU-repeat-{replicate}") for replicate in protocol.REPLICATES]

    summary = summarize_rows(
        [
            _row(replicate, runtimes[replicate], source, probe["runtime_fingerprint"])
            for replicate in protocol.REPLICATES
        ],
        probe,
        source,
    )

    assert summary["status"] == "complete"
    assert summary["all_repeats_match_probe_runtime"] is False
    assert len({row["runtime_fingerprint"] for row in summary["repeat_runtime_fingerprints"]}) == 3

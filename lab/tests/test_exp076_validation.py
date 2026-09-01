from __future__ import annotations

import copy

import pytest

from lab.experiments.exp076 import authority, protocol, runner, validation


def test_runner_emits_the_complete_equal_evaluation_schedule() -> None:
    observed = {
        "eval_count": 2,
        "elapsed_seconds": 3.0,
        "best_feasible_loss": 1.5,
        "loss_sha256": "1" * 64,
        "feasible_sha256": "2" * 64,
        "params_sha256": "3" * 64,
    }

    trace = runner.equal_evaluation_trace([observed], population=2)

    assert [entry["eval_count"] for entry in trace] == list(protocol.TRACE_EVALUATIONS)
    assert trace[0] == {"eval_count": 1, "status": "unreachable"}
    assert trace[1] == observed | {"status": "observed"}
    assert trace[2] == {"eval_count": 4, "status": "missed"}


def _trace(population: int, recorded: int = 100) -> list[dict]:
    entries = []
    for count in protocol.TRACE_EVALUATIONS:
        if count % population:
            entries.append({"eval_count": count, "status": "unreachable"})
        elif count > recorded:
            entries.append({"eval_count": count, "status": "missed"})
        else:
            entries.append(
                {
                    "eval_count": count,
                    "status": "observed",
                    "elapsed_seconds": count,
                    "best_feasible_loss": 1.0,
                    "loss_sha256": "1" * 64,
                    "feasible_sha256": "2" * 64,
                    "params_sha256": "3" * 64,
                }
            )
    return entries


def _row(arm: str = protocol.NAADAM, population: int = 1) -> dict:
    task = (328, 76_101, 0, arm, population)
    task_id = protocol.task_id(*task)
    recorded = 100 if population == 1 else 96
    diagnostics = {
        "population_size": population,
        "generation_count": recorded // population,
        "evaluations_per_chain": recorded // population,
        "reset_thresholds": list(protocol.RESET_THRESHOLDS) if arm == protocol.RESET_NAADAM else [],
        "reset_events": [],
        "noise_schedule_reset": False,
        "reset_rng_draws": 0,
    }
    if population > 1:
        diagnostics.update(
            {
                "shared_explicit_fork": True,
                "chain0_preserves_p1_rng": True,
                "initial_noise_key_sha256_by_chain": [f"{index + 1:064x}" for index in range(population)],
                "per_chain_best_feasible_loss": [1.0] * population,
                "best_feasible_loss": 1.0,
            }
        )
    if arm == protocol.RESET_NAADAM:
        diagnostics["reset_events"] = [
            {
                "threshold": threshold,
                "scored_seconds": protocol.BUDGET_SECONDS * threshold,
                "eval_count_before_reset": (int(recorded * threshold) // population * population),
                "iteration_before_reset": int(recorded * threshold) // population,
                "reanchored_chain_count": population,
                "best_feasible_loss_before_reset": 1.0,
                **(
                    {"archive_params_sha256": "4" * 64}
                    if population == 1
                    else {"archive_params_sha256_by_chain": ["4" * 64] * population}
                ),
                "optimizer_state_reinitialized": True,
                "noise_key_sha256_before": "e" * 64,
                "noise_key_sha256_after": "e" * 64,
            }
            for threshold in protocol.RESET_THRESHOLDS
        ]
    curve = {
        f"{fraction:.2f}": {
            "status": "observed",
            "best_feasible_loss": 1.0,
            "eval_count": int(recorded * fraction) // population * population,
            "elapsed_seconds": protocol.BUDGET_SECONDS * fraction,
        }
        for fraction in protocol.CHECKPOINT_FRACTIONS
    }
    return {
        "schema_version": 1,
        "experiment": protocol.EXPERIMENT,
        "task_id": task_id,
        "topology_seed": task[0],
        "optimizer_seed": task[1],
        "replicate": task[2],
        "arm": arm,
        "population_size": population,
        "budget_seconds": protocol.BUDGET_SECONDS,
        "status": "success",
        "campaign_source_fingerprint": "a" * 64,
        "invocation": None if arm == protocol.CONTROL else dict(authority.PUBLIC_INVOCATION),
        "runtime_fingerprint": "b" * 64,
        "evaluator_fingerprint": "c" * 64,
        "runtime_provenance": {},
        "runtime_host_match": {"blocking_match": True},
        "base_hash": "d" * 64,
        "fork_state_fingerprint": "f" * 64,
        "preclock_eval_count": 0,
        "strict_clock_ok": True,
        "retained_finite_feasible": True,
        "best_feasible_loss": 1.0,
        "eval_count": recorded,
        "recorded_eval_count": recorded,
        "feasible_fraction": 0.5,
        "scored_seconds": protocol.BUDGET_SECONDS,
        "wall_seconds": protocol.BUDGET_SECONDS + 10,
        "wall_minus_scored_seconds": 10,
        "feasible_loss_curve": curve,
        "equal_evaluation_trace": _trace(population, recorded),
        "algorithm_diagnostics": diagnostics,
        "accelerator": {"device_kind": "NVIDIA H100 80GB HBM3"},
        "compilation_cache_policy": "fresh_task_id_directory",
        "compilation_cache_directory": f"/workspace/.jax-cache/exp076/{task_id}",
        "organizer_0590_reproduction_claimed": False,
    }


def test_validation_accepts_exact_public_invocation_and_reset_rng_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)

    assert validation.validate_row(
        row,
        "a" * 64,
        "b" * 64,
        "c" * 64,
        expected_base="d" * 64,
        expected_fork="f" * 64,
    ) == (328, 76_101, 0, protocol.RESET_NAADAM, 1)


def test_validation_requires_every_frozen_equal_evaluation_checkpoint(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row()
    row["equal_evaluation_trace"].pop()

    with pytest.raises(ValueError, match="indices are incomplete"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_validation_rejects_invocation_alias_runtime_and_reset_noise_drift(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)
    aliased = copy.deepcopy(row)
    aliased["invocation"].pop("noise_anneal_iters")
    with pytest.raises(ValueError, match="public invocation"):
        validation.validate_row(aliased, "a" * 64, "b" * 64, "c" * 64)

    runtime = copy.deepcopy(row)
    runtime["runtime_fingerprint"] = "0" * 64
    with pytest.raises(ValueError, match="runtime fingerprint"):
        validation.validate_row(runtime, "a" * 64, "b" * 64, "c" * 64)

    reset = copy.deepcopy(row)
    reset["algorithm_diagnostics"]["noise_schedule_reset"] = True
    with pytest.raises(ValueError, match="noise schedule"):
        validation.validate_row(reset, "a" * 64, "b" * 64, "c" * 64)


def test_validation_rejects_reset_before_its_wall_clock_threshold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)
    row["algorithm_diagnostics"]["reset_events"][0]["scored_seconds"] = 53.9

    with pytest.raises(ValueError, match="reset timing"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_validation_bounds_reset_events_to_admitted_evaluations(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)
    row["algorithm_diagnostics"]["reset_events"][1]["eval_count_before_reset"] = 101

    with pytest.raises(ValueError, match="admitted evaluations"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_validation_bounds_reset_reanchors_to_the_population(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)
    row["algorithm_diagnostics"]["reset_events"][0]["reanchored_chain_count"] = 2

    with pytest.raises(ValueError, match="reanchored chain count"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_validation_binds_scalar_reset_reanchors_to_the_archive_hash(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM)
    row["algorithm_diagnostics"]["reset_events"][0]["archive_params_sha256"] = None

    with pytest.raises(ValueError, match="scalar reset archive"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_validation_requires_the_shared_explicit_fork(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.NAADAM, population=4)
    row["algorithm_diagnostics"]["shared_explicit_fork"] = False

    with pytest.raises(ValueError, match="shared explicit fork"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_validation_requires_the_p1_noise_key_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.NAADAM, population=4)
    row["algorithm_diagnostics"]["chain0_preserves_p1_rng"] = False

    with pytest.raises(ValueError, match="chain-0 p1 RNG"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_validation_requires_unique_per_chain_noise_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.NAADAM, population=4)
    row["algorithm_diagnostics"]["initial_noise_key_sha256_by_chain"] = ["1" * 64] * 4

    with pytest.raises(ValueError, match="initial noise key hashes"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_validation_requires_one_best_loss_per_chain(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.NAADAM, population=4)
    row["algorithm_diagnostics"]["per_chain_best_feasible_loss"].pop()

    with pytest.raises(ValueError, match="per-chain losses"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_validation_reconciles_generations_with_recorded_evaluations(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.NAADAM, population=4)
    row["algorithm_diagnostics"]["generation_count"] = 23

    with pytest.raises(ValueError, match="generation diagnostics"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)


def test_population_reset_archive_hashes_match_the_reanchored_chains(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(validation, "validate_runtime_provenance_v2", lambda *_args, **_kwargs: {})
    row = _row(protocol.RESET_NAADAM, population=4)
    row["algorithm_diagnostics"]["reset_events"][0]["archive_params_sha256_by_chain"][0] = None

    with pytest.raises(ValueError, match="per-chain reset archive"):
        validation.validate_row(row, "a" * 64, "b" * 64, "c" * 64)

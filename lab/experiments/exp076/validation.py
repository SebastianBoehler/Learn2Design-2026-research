"""Fail-closed validation of provenance-bound EXP-076 result rows."""

from __future__ import annotations

import math
from pathlib import Path

from lab.campaigns.runtime_provenance_v2 import validate_runtime_provenance_v2

from . import protocol
from .authority import PUBLIC_INVOCATION
from .validation_evidence import loss as _loss
from .validation_evidence import number as _number
from .validation_evidence import sha as _sha
from .validation_evidence import validate_curve as _validate_curve
from .validation_evidence import validate_trace as _validate_trace


def _validate_diagnostics(row: dict, arm: str, population: int) -> None:
    diagnostics = row.get("algorithm_diagnostics")
    if not isinstance(diagnostics, dict) or diagnostics.get("population_size") != population:
        raise ValueError("algorithm population diagnostics mismatch")
    generations = diagnostics.get("generation_count")
    if not isinstance(generations, int) or generations <= 0:
        raise ValueError("algorithm generation count is invalid")
    evaluations_per_chain = _number(diagnostics.get("evaluations_per_chain"), "evaluations per chain", 1)
    if (
        row["recorded_eval_count"] % population
        or generations * population != row["recorded_eval_count"]
        or evaluations_per_chain != generations
    ):
        raise ValueError("algorithm generation diagnostics disagree with recorded evaluations")
    if diagnostics.get("noise_schedule_reset") is not False:
        raise ValueError("noise schedule was reset")
    if diagnostics.get("reset_rng_draws") != 0:
        raise ValueError("reset consumed an RNG draw")
    if population > 1 and diagnostics.get("shared_explicit_fork") is not True:
        raise ValueError("population did not preserve the shared explicit fork")
    if population > 1 and diagnostics.get("chain0_preserves_p1_rng") is not True:
        raise ValueError("population did not preserve the chain-0 p1 RNG path")
    if population > 1:
        key_hashes = diagnostics.get("initial_noise_key_sha256_by_chain")
        if not isinstance(key_hashes, list) or len(key_hashes) != population:
            raise ValueError("population initial noise key hashes are invalid")
        try:
            normalized_keys = [_sha(value, "population initial noise key") for value in key_hashes]
        except ValueError as error:
            raise ValueError("population initial noise key hashes are invalid") from error
        if len(set(normalized_keys)) != population:
            raise ValueError("population initial noise key hashes are not unique")
        per_chain = diagnostics.get("per_chain_best_feasible_loss")
        if not isinstance(per_chain, list) or len(per_chain) != population:
            raise ValueError("population per-chain losses are invalid")
        finite_losses = [_loss(value, "population per-chain loss") for value in per_chain if value is not None]
        if (
            not finite_losses
            or min(finite_losses) != row["best_feasible_loss"]
            or diagnostics.get("best_feasible_loss") != row["best_feasible_loss"]
        ):
            raise ValueError("population per-chain losses disagree with the row")
    expected_thresholds = list(protocol.RESET_THRESHOLDS) if arm == protocol.RESET_NAADAM else []
    if diagnostics.get("reset_thresholds") != expected_thresholds:
        raise ValueError("reset thresholds mismatch")
    events = diagnostics.get("reset_events")
    if arm != protocol.RESET_NAADAM:
        if events != []:
            raise ValueError("non-reset arm carries reset events")
        return
    if not isinstance(events, list) or len(events) != len(protocol.RESET_THRESHOLDS):
        raise ValueError("reset event diagnostics mismatch")
    prior_seconds, prior_count, prior_iteration = 0.0, 0, 0
    for event, threshold in zip(events, protocol.RESET_THRESHOLDS, strict=True):
        if event.get("threshold") != threshold:
            raise ValueError("reset event threshold mismatch")
        if event.get("optimizer_state_reinitialized") is not True:
            raise ValueError("reset did not reinitialize optimizer state")
        reanchored = event.get("reanchored_chain_count")
        if isinstance(reanchored, bool) or not isinstance(reanchored, int) or not 0 <= reanchored <= population:
            raise ValueError("reset reanchored chain count is invalid")
        if population == 1:
            archive = event.get("archive_params_sha256")
            if "archive_params_sha256" not in event or "archive_params_sha256_by_chain" in event:
                raise ValueError("scalar reset archive field mismatch")
            if reanchored:
                _sha(archive, "scalar reset archive")
                _loss(event.get("best_feasible_loss_before_reset"), "reset archive loss")
            elif archive is not None or event.get("best_feasible_loss_before_reset") is not None:
                raise ValueError("scalar reset archive exists without a reanchor")
        else:
            archives = event.get("archive_params_sha256_by_chain")
            if (
                "archive_params_sha256" in event
                or not isinstance(archives, list)
                or len(archives) != population
                or sum(value is not None for value in archives) != reanchored
            ):
                raise ValueError("per-chain reset archive fields are inconsistent")
            try:
                for value in archives:
                    if value is not None:
                        _sha(value, "per-chain reset archive")
            except ValueError as error:
                raise ValueError("per-chain reset archive hash is invalid") from error
            if reanchored:
                _loss(event.get("best_feasible_loss_before_reset"), "reset archive loss")
            elif event.get("best_feasible_loss_before_reset") is not None:
                raise ValueError("per-chain reset archive loss exists without a reanchor")
        if event.get("noise_key_sha256_before") != event.get("noise_key_sha256_after"):
            raise ValueError("reset consumed or changed the noise RNG key")
        _sha(event.get("noise_key_sha256_before"), "reset noise key")
        count = event.get("eval_count_before_reset")
        if not isinstance(count, int) or count <= 0:
            raise ValueError("reset event lacks evaluation identity")
        if count <= prior_count or count > row["recorded_eval_count"] or count % population:
            raise ValueError("reset event falls outside admitted evaluations")
        iteration = event.get("iteration_before_reset")
        if (
            isinstance(iteration, bool)
            or not isinstance(iteration, int)
            or iteration != count // population
            or iteration <= prior_iteration
        ):
            raise ValueError("reset event does not preserve global iteration")
        seconds = _number(event.get("scored_seconds"), "reset scored seconds")
        if not threshold * protocol.BUDGET_SECONDS <= seconds <= row["scored_seconds"]:
            raise ValueError("reset timing falls outside the scored threshold window")
        if seconds < prior_seconds:
            raise ValueError("reset timing is not monotonic")
        prior_seconds, prior_count, prior_iteration = seconds, count, iteration


def validate_row(
    row: dict,
    source: str,
    runtime_fingerprint: str,
    evaluator_fingerprint: str,
    *,
    expected_base: str | None = None,
    expected_fork: str | None = None,
) -> tuple[int, int, int, str, int]:
    key = (
        row.get("topology_seed"),
        row.get("optimizer_seed"),
        row.get("replicate"),
        row.get("arm"),
        row.get("population_size"),
    )
    try:
        expected_task_id = protocol.task_id(*key)
    except (TypeError, ValueError) as error:
        raise ValueError("row is outside the frozen EXP-076 matrix") from error
    checks = (
        (row.get("schema_version") == 1, "schema"),
        (row.get("experiment") == protocol.EXPERIMENT, "experiment"),
        (row.get("task_id") == expected_task_id, "task ID"),
        (row.get("budget_seconds") == protocol.BUDGET_SECONDS, "budget"),
        (row.get("campaign_source_fingerprint") == source, "campaign source"),
        (row.get("runtime_fingerprint") == runtime_fingerprint, "runtime fingerprint"),
        (row.get("evaluator_fingerprint") == evaluator_fingerprint, "evaluator fingerprint"),
        (row.get("status") == "success", "lifecycle"),
        (row.get("preclock_eval_count") == 0, "pre-clock evaluation"),
        (row.get("strict_clock_ok") is True, "strict clock"),
        (row.get("retained_finite_feasible") is True, "finite feasible archive"),
        (row.get("organizer_0590_reproduction_claimed") is False, "organizer claim"),
    )
    for valid, label in checks:
        if not valid:
            raise ValueError(f"{label} mismatch")
    arm, population = key[3], key[4]
    expected_invocation = None if arm == protocol.CONTROL else PUBLIC_INVOCATION
    if row.get("invocation") != expected_invocation:
        raise ValueError("public invocation mismatch")
    if row.get("runtime_host_match", {}).get("blocking_match") is not True:
        raise ValueError("blocking runtime host match failed")
    if row.get("accelerator", {}).get("device_kind") != "NVIDIA H100 80GB HBM3":
        raise ValueError("accelerator identity mismatch")
    validate_runtime_provenance_v2(
        row.get("runtime_provenance"),
        expected_runtime=runtime_fingerprint,
        expected_evaluator=evaluator_fingerprint,
    )
    for field in ("base_hash", "fork_state_fingerprint"):
        _sha(row.get(field), field)
    if expected_base is not None and row.get("base_hash") != expected_base:
        raise ValueError("probe-bound base hash mismatch")
    if expected_fork is not None and row.get("fork_state_fingerprint") != expected_fork:
        raise ValueError("probe-bound fork hash mismatch")
    _loss(row.get("best_feasible_loss"), "best feasible loss")
    evaluations, recorded = row.get("eval_count"), row.get("recorded_eval_count")
    if not isinstance(evaluations, int) or not isinstance(recorded, int) or recorded <= 0:
        raise ValueError("evaluation counts are invalid")
    if not recorded <= evaluations <= recorded + population:
        raise ValueError("internal and recorded evaluation counts diverged")
    scored = _number(row.get("scored_seconds"), "scored seconds")
    wall = _number(row.get("wall_seconds"), "wall seconds")
    difference = _number(row.get("wall_minus_scored_seconds"), "wall minus scored seconds")
    if scored < protocol.BUDGET_SECONDS or wall < scored or not math.isclose(wall - scored, difference, abs_tol=1e-6):
        raise ValueError("wall-clock decomposition mismatch")
    _number(row.get("feasible_fraction"), "feasible fraction")
    if row["feasible_fraction"] > 1:
        raise ValueError("feasible fraction exceeds one")
    if row.get("compilation_cache_policy") != "fresh_task_id_directory":
        raise ValueError("compilation cache policy mismatch")
    cache = row.get("compilation_cache_directory")
    if not isinstance(cache, str) or Path(cache).name != row["task_id"]:
        raise ValueError("compilation cache identity mismatch")
    _validate_curve(row)
    _validate_trace(row, population)
    _validate_diagnostics(row, arm, population)
    return key

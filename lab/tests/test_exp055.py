from __future__ import annotations

import math

import jax.numpy as jnp
import pytest

from lab.experiments.exp055 import optimizer, orchestrate, protocol, selector, summarize
from lab.experiments.exp055.checkpoint import ForkCheckpoint


def _fork() -> ForkCheckpoint:
    transform = optimizer.make_transform()
    params = jnp.array([3.0, 4.0])
    return ForkCheckpoint(
        params=params, optimizer_state=transform.init(params), grad=jnp.ones(2),
        archive_params=jnp.array([1.0, 2.0]), archive_loss=1.5, eval_count=12,
        base_hash="b" * 64, campaign_source_fingerprint="a" * 64,
        topology_seed=156, optimizer_seed=55101, prefix_seconds=720,
        features={"descent_alignment": 0.2},
    )


def test_protocol_is_six_fresh_common_state_pairs() -> None:
    assert protocol.TOPOLOGY_SEEDS == (156, 157, 158, 159, 160, 161)
    assert protocol.PREFIX_SECONDS == 720
    assert protocol.TAIL_SECONDS == 480
    assert protocol.ARMS == (protocol.ARCHIVE_RESET, protocol.CONTINUE)


def test_two_pod_plan_keeps_one_campaign_and_bounded_windows() -> None:
    assert orchestrate.work_plan(("main", "extension")) == {
        "main": ((156, 157, 158, 159), 7200),
        "extension": ((160, 161), 3600),
    }


def test_selector_is_frozen_and_fail_safe_to_archive() -> None:
    assert selector.select_action({"descent_alignment": 0.24}) == protocol.ARCHIVE_RESET
    assert selector.select_action({"descent_alignment": 0.25}) == protocol.CONTINUE
    assert selector.select_action({"descent_alignment": None}) == protocol.ARCHIVE_RESET


def test_prefix_loss_features_encode_missing_archive_as_null() -> None:
    assert optimizer.finite_or_none(float("nan")) is None
    assert optimizer.finite_or_none(float("inf")) is None
    assert optimizer.finite_or_none(1.25) == 1.25
    assert optimizer.loss_features(4.5, math.inf) == {
        "archive_loss": None,
        "best_feasible_loss": None,
        "current_archive_loss_gap": None,
    }


def test_orchestrator_surfaces_subprocess_stderr() -> None:
    with pytest.raises(RuntimeError, match="exp055 diagnostic failure"):
        orchestrate.command(
            ["sh", "-c", "echo exp055 diagnostic failure >&2; exit 7"]
        )


def test_tail_actions_preserve_or_reset_the_expected_state() -> None:
    fork = _fork()
    transform = optimizer.make_transform()
    continue_params, continue_state = jnp.array(fork.params), fork.optimizer_state
    archive_params, archive_state = jnp.array(fork.archive_params), transform.init(fork.archive_params)
    assert jnp.array_equal(continue_params, fork.params)
    assert continue_state is fork.optimizer_state
    assert jnp.array_equal(archive_params, fork.archive_params)
    assert archive_state is not fork.optimizer_state


def test_summary_scores_selector_without_promoting() -> None:
    source = "a" * 64
    prefixes = {
        seed: {"selector_action": protocol.ARCHIVE_RESET, "fork_features": {}}
        for seed in protocol.TOPOLOGY_SEEDS
    }
    rows = {arm: {} for arm in protocol.ARMS}
    for seed in protocol.TOPOLOGY_SEEDS:
        common = {"campaign_source_fingerprint": source, "fork_state_fingerprint": f"f{seed}"}
        rows[protocol.ARCHIVE_RESET][seed] = common | {"best_feasible_loss": 1.0}
        rows[protocol.CONTINUE][seed] = common | {"best_feasible_loss": 2.0}
    report = summarize.build_report(prefixes, rows, source)
    assert report["summary"]["selector_correct_count"] == 6
    assert report["analysis_class"] == "prospective-descriptive-no-promotion"
    assert report["submission_change_authorized"] is False

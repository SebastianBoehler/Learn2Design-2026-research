from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from lab.active_trajectory.protocol import ACTIONS, ARCHIVE_RESET, CONTINUE
from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue
from lab.experiments.exp069.orchestrate import build_campaign, validate_launch_target
from lab.experiments.exp069.campaign import (
    GPU_ID,
    GPU_RATE,
    POD_WINDOW_SECONDS,
    SCORED_SECONDS,
    USER_COST_CEILING,
    archive_stopped_attempt,
    create_arguments,
    projected_cost,
    validate_live_gate,
)
from lab.experiments.exp069.protocol import (
    EXPERIMENT,
    OPTIMIZER_SEED,
    PREFIX_SECONDS,
    TAIL_SECONDS,
    TOPOLOGY_SEEDS,
    arm_order,
    trajectory_for_arm,
)
from lab.experiments.exp069.summary import summarize_campaign
from lab.experiments.exp069.validation import validate_campaign_rows
from lab.experiments.exp069 import runner
from lab.experiments.exp069.resumable import validate as validate_resumable
from lab.experiments.exp069.stages import run_topology_stages
from lab.experiments.exp069.execution import setup_command
from lab.experiments.exp069 import remote


SOURCE = "a" * 64
ARTIFACT = "c70390314829ec52095b29225038f9e3e193575d3325582b6e8f38ebb29679dc"
DATASET = "149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7"


class _PublicObjective:
    bounds = np.asarray([[0.0, 0.0], [1.0, 1.0]])
    optimization_pairs = (("m1", "x"), ("m2", "x"))


class _FastObjective(_PublicObjective):
    def __init__(self, seed: int, seconds: int) -> None:
        self.max_time = seconds
        self.time_elapsed = 0.0
        self.eval_count = 0
        self.loss_history: list[float] = []
        self.is_feasible_history: list[bool] = []
        self.problem_spec = {"type": "UIFOProblem", "topology_seed": seed}

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def random_params_unbounded(self, *, rng_key):
        del rng_key
        return np.asarray([1.0, -1.0])

    def warmup_value_and_grad(self) -> None:
        pass

    def start_logging(self) -> None:
        pass

    def value_and_grad(self, params):
        loss = np.sum(np.square(params))
        grad = 2.0 * params
        self.time_elapsed += 30.0
        self.eval_count += 1
        self.loss_history.append(float(loss))
        self.is_feasible_history.append(True)
        return loss, grad


def _artifact() -> dict:
    return {
        "local_gate_passed": True,
        "config": {"alpha": 1.0},
        "minimum_role_support": 1,
        "maximum_role_q75_error": 0.5,
        "role_values": {"m#:x": 0.75},
        "role_support": {"m#:x": 10},
        "role_q75_error": {"m#:x": 0.1},
    }


def _identity(seed: int) -> dict[str, object]:
    return {
        "experiment": EXPERIMENT,
        "topology_seed": seed,
        "optimizer_seed": OPTIMIZER_SEED,
        "campaign_source_fingerprint": SOURCE,
        "artifact_sha256": ARTIFACT,
        "dataset_sha256": DATASET,
        "base_hash": f"{seed:064x}",
        "fork_state_fingerprint": f"{seed + 1000:064x}",
    }


def _rows(wins: int) -> tuple[list[dict], list[dict]]:
    prefixes, tails = [], []
    for index, seed in enumerate(TOPOLOGY_SEEDS):
        identity = _identity(seed)
        prefixes.append(
            identity
            | {
                "stage": "prefix",
                "arm": None,
                "status": "success",
                "strict_clock_ok": True,
                "preclock_eval_count": 0,
                "prefix_seconds": PREFIX_SECONDS,
                "tail_seconds": None,
                "scored_seconds": 120.0,
                "best_feasible_loss": 2.0,
            }
        )
        for arm in ACTIONS:
            loss = 2.0
            if arm != ARCHIVE_RESET and index < wins:
                loss = 1.5
            replay = {
                "source_current_params_hash": "1" * 64,
                "inherited_archive_params_hash": "2" * 64,
                "start_params_hash": (
                    "2" * 64
                    if arm == ARCHIVE_RESET
                    else "3" * 64
                    if arm == "role-prior-rescue"
                    else "1" * 64
                ),
                "updated_count": 0 if arm != "role-prior-rescue" else 2,
            }
            tails.append(
                identity
                | {
                    "stage": "tail",
                    "arm": arm,
                    "status": "success",
                    "strict_clock_ok": True,
                    "preclock_eval_count": 0,
                    "prefix_seconds": PREFIX_SECONDS,
                    "tail_seconds": TAIL_SECONDS,
                    "scored_seconds": 480.0,
                    "best_feasible_loss": loss,
                    "exploration_fraction": 0.4,
                    "scheduled_exploration_fraction": 0.4,
                    "scheduled_terminal_refinement_fraction": 0.4,
                    "terminal_refinement_fraction": 0.4,
                    "retained_feasible_archive": True,
                    "action_replay": replay,
                    "decision_records": [],
                }
            )
    return prefixes, tails


def test_protocol_freezes_matrix_and_counterbalances_all_actions() -> None:
    assert EXPERIMENT == "EXP-069S-action-viability-scheduled-clock"
    assert TOPOLOGY_SEEDS == tuple(range(308, 328))
    assert OPTIMIZER_SEED == 69101
    assert PREFIX_SECONDS == 120 and TAIL_SECONDS == 480
    first_positions = [arm_order(seed)[0] for seed in TOPOLOGY_SEEDS]
    assert {action: first_positions.count(action) for action in ACTIONS} == {
        action: 5 for action in ACTIONS
    }
    for action in ACTIONS:
        trajectory = trajectory_for_arm(action)
        assert trajectory.tokens[0].action == action
        assert trajectory.tokens[1].action == CONTINUE
        assert sum(token.micro_windows for token in trajectory.tokens) == 8


def test_role_prior_rescue_uses_only_public_contract() -> None:
    candidate, replay = apply_confident_role_prior_rescue(
        _PublicObjective(), np.zeros(2), _artifact()
    )
    assert candidate.tolist() == pytest.approx([np.log(3.0), np.log(3.0)])
    assert replay["authorized_count"] == 2
    assert replay["updated_count"] == 2


def test_gate_requires_five_wins_for_each_retained_action() -> None:
    prefixes, tails = _rows(4)
    report = summarize_campaign(prefixes, tails)
    assert report["fit_generator_authorized"] is False
    assert report["retained_learned_actions"] == []
    prefixes, tails = _rows(5)
    report = summarize_campaign(prefixes, tails)
    assert report["fit_generator_authorized"] is True
    assert set(report["retained_learned_actions"]) == set(ACTIONS) - {ARCHIVE_RESET}


def test_campaign_rows_fail_on_identity_and_boolean_metric() -> None:
    prefixes, tails = _rows(5)
    validate_campaign_rows(prefixes, tails)
    tails[0]["best_feasible_loss"] = True
    with pytest.raises(ValueError, match="best_feasible_loss"):
        validate_campaign_rows(prefixes, tails)


def test_atomic_boundary_overshoot_does_not_raise_the_frozen_forty_percent_schedule() -> None:
    prefixes, tails = _rows(5)
    row = tails[0]
    row["scored_seconds"] = 480.3225255012512
    row["exploration_fraction"] = 0.40015466610590616
    row["terminal_refinement_fraction"] = 0.4003827655315399
    row["exploration_boundary"] = {
        "target_seconds": 240.0,
        "actual_seconds": 240.0927996635437,
        "overshoot_seconds": 0.0927996635437,
        "evaluation_started_seconds": 239.98,
        "evaluation_finished_seconds": 240.0927996635437,
    }
    validate_campaign_rows(prefixes, tails)


def test_scheduled_start_accounting_accepts_atomic_refinement_shortfall() -> None:
    prefixes, tails = _rows(5)
    row = tails[0]
    row["scored_seconds"] = 480.1614305973053
    row["exploration_fraction"] = 0.40088418165842693
    row["terminal_refinement_fraction"] = 0.39938480854034425
    row["exploration_boundary"] = {
        "target_seconds": 240.0,
        "actual_seconds": 240.52986073493958,
        "overshoot_seconds": 0.5298607349395752,
        "evaluation_started_seconds": 239.60294246673584,
        "evaluation_finished_seconds": 240.52986073493958,
    }
    validate_campaign_rows(prefixes, tails)


def test_scheduled_shares_cannot_raise_the_frozen_action_allocation() -> None:
    prefixes, tails = _rows(5)
    tails[0]["scheduled_exploration_fraction"] = 0.401
    with pytest.raises(ValueError, match="scheduled 40/60 shares"):
        validate_campaign_rows(prefixes, tails)


def test_measured_phases_must_conserve_the_scored_tail_clock() -> None:
    prefixes, tails = _rows(5)
    tails[0]["scored_seconds"] = 479.0
    with pytest.raises(ValueError, match="conserve the scored tail clock"):
        validate_campaign_rows(prefixes, tails)


def test_action_allocation_after_the_boundary_is_not_atomic_overshoot() -> None:
    prefixes, tails = _rows(5)
    row = tails[0]
    row["scored_seconds"] = 480.0927996635437
    row["exploration_fraction"] = 0.40015466610590616
    row["exploration_boundary"] = {
        "target_seconds": 240.0,
        "actual_seconds": 240.0927996635437,
        "overshoot_seconds": 0.0927996635437,
        "evaluation_started_seconds": 240.01,
        "evaluation_finished_seconds": 240.0927996635437,
    }
    with pytest.raises(ValueError, match="invalid atomic action-boundary evidence"):
        validate_campaign_rows(prefixes, tails)


def test_action_transition_overhead_is_negligibly_bounded() -> None:
    prefixes, tails = _rows(5)
    row = tails[0]
    row["scored_seconds"] = 480.2
    row["exploration_fraction"] = 240.2 / 600
    row["exploration_boundary"] = {
        "target_seconds": 240.0,
        "actual_seconds": 240.05,
        "overshoot_seconds": 0.05,
        "evaluation_started_seconds": 239.0,
        "evaluation_finished_seconds": 240.05,
    }
    with pytest.raises(ValueError, match="transition overhead"):
        validate_campaign_rows(prefixes, tails)


def test_orchestrator_requires_exact_approved_pod() -> None:
    campaign = build_campaign(
        SOURCE,
        ARTIFACT,
        DATASET,
        pod_id="pod123",
        pod_name="learn2design-exp069-h100-20260827",
    )
    validate_launch_target("pod123", "learn2design-exp069-h100-20260827", campaign)
    with pytest.raises(ValueError, match="approved pod"):
        validate_launch_target("wrong-id", "wrong-name", campaign)
    assert json.loads(json.dumps(campaign, allow_nan=False))["status"] == "prepared"


def test_a40_resource_gate_covers_full_matrix_with_hard_termination() -> None:
    assert SCORED_SECONDS == 40_800
    maximum = projected_cost(GPU_RATE, 0.03, POD_WINDOW_SECONDS)
    assert maximum < USER_COST_CEILING
    gate = validate_live_gate(
        {"clientBalance": 8.88, "currentSpendPerHr": 0.03},
        [
            {
                "gpuId": GPU_ID,
                "displayName": "A40",
                "available": True,
                "secureCloud": True,
                "securePricePerHr": GPU_RATE,
                "dataCenterAvailability": [
                    {"dataCenterId": "EU-SE-1", "stockStatus": "Low"}
                ],
            }
        ],
    )
    assert gate["maximum_cost"] == pytest.approx(maximum)
    arguments = create_arguments("2026-08-28T12:00:00Z")
    assert arguments[arguments.index("--terminate-after") + 1] == "2026-08-28T12:00:00Z"


def test_runner_replays_one_prefix_into_all_four_strict_clock_tails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = "a" * 64
    monkeypatch.setattr(runner, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(runner, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(runner, "require_source", lambda expected: expected)
    monkeypatch.setattr(runner, "_artifact", _artifact)
    monkeypatch.setattr(
        runner,
        "_objective",
        lambda seed, seconds, algorithm: _FastObjective(seed, seconds),
    )
    result = runner.run_topology(TOPOLOGY_SEEDS[0], source)
    assert result["prefix"]["scored_seconds"] == PREFIX_SECONDS
    assert set(result["tails"]) == set(ACTIONS)
    for arm, row in result["tails"].items():
        assert row["scored_seconds"] == TAIL_SECONDS
        assert row["strict_clock_ok"] is True
        assert row["fork_state_fingerprint"] == result["prefix"]["fork_state_fingerprint"]
        assert row["terminal_refinement_fraction"] >= 0.4
        if arm == "role-prior-rescue":
            assert row["action_replay"]["updated_count"] == 2
    resumable = validate_resumable(source, tmp_path / "results")
    assert resumable["completed_stages"] == 5
    assert resumable["complete_topology_seeds"] == [TOPOLOGY_SEEDS[0]]


def test_stage_salvage_rejects_a_missing_remote_result(tmp_path: Path) -> None:
    def fail_run(stage, arm, remaining):
        raise RuntimeError("ssh disconnected")

    with pytest.raises(RuntimeError, match="salvage failed"):
        run_topology_stages(
            TOPOLOGY_SEEDS[0],
            pod_id="pod123",
            source=SOURCE,
            timeout_seconds=10,
            progress_path=tmp_path / "progress.jsonl",
            run=fail_run,
            sync=lambda: None,
            validate=lambda stage, arm: (_ for _ in ()).throw(RuntimeError("missing row")),
        )


def test_remote_setup_creates_the_venv_root_not_its_bin_directory() -> None:
    command = setup_command(SOURCE)
    assert "python3 -m venv /opt/l2d-exp069s;" in command
    assert "python3 -m venv /opt/l2d-exp069s/bin" not in command


def test_retry_archives_only_an_exact_stopped_attempt(tmp_path: Path) -> None:
    prior = build_campaign(SOURCE, pod_id="pod123", pod_name="exact-name") | {
        "status": "failed"
    }
    archive_stopped_attempt(
        tmp_path,
        prior,
        lambda pod_id: {"id": pod_id, "name": "exact-name", "runtimeStatus": "stopped"},
    )
    archived = tmp_path / "attempts/pod123/campaign.json"
    assert json.loads(archived.read_text()) == prior
    with pytest.raises(RuntimeError, match="live resource"):
        archive_stopped_attempt(
            tmp_path,
            prior,
            lambda pod_id: {"id": pod_id, "name": "exact-name", "runtimeStatus": "running"},
        )


def test_empty_remote_result_tree_does_not_hash_phantom_stdin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    commands: list[str] = []
    monkeypatch.setattr(remote, "command", lambda argv, timeout=None: "")

    def fake_ssh(info, key, command, timeout=60):
        commands.append(command)
        return ""

    monkeypatch.setattr(remote, "ssh", fake_ssh)
    remote.sync_tree(
        {"ssh": {"ip": "example", "port": 22}},
        tmp_path / "key",
        Path("/remote/empty"),
        tmp_path / "local",
    )
    assert any("xargs -0 -r sha256sum" in command for command in commands)

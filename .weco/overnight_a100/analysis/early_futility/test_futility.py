from pathlib import Path

import pytest

from futility import (
    decide,
    normalized_residual,
    replay_holdout,
    select_checkpoint,
    zero_failure_upper_95,
)
from models import Campaign, GateRule, PairCurve, RunCurve
from prefixes import PrefixEffect


def _pair(experiment: str, seed: int, prefix_delta: float, final_delta: float) -> PairCurve:
    control_prefix = 2.0
    control = RunCurve(
        Path(f"{experiment}-{seed}-c.json"),
        f"{experiment}-{seed}-c",
        experiment,
        seed,
        "control",
        "base",
        100.0,
        2.0,
        {0.25: control_prefix},
        (),
    )
    candidate = RunCurve(
        Path(f"{experiment}-{seed}-x.json"),
        f"{experiment}-{seed}-x",
        experiment,
        seed,
        "candidate",
        "base",
        100.0,
        2.0 + final_delta,
        {0.25: control_prefix + prefix_delta},
        (),
    )
    return PairCurve(experiment, seed, control, candidate, final_delta)


def _campaign(
    experiment: str,
    effects: list[tuple[int, float, float]],
    *,
    passed: bool,
    sealed: bool = False,
    required_wins: int = 1,
) -> Campaign:
    return Campaign(
        experiment,
        Path(f"{experiment}-gate.json"),
        f"{experiment}-gate",
        passed,
        sealed,
        GateRule(required_wins, -0.05),
        tuple(_pair(experiment, *row) for row in effects),
    )


def test_either_attainable_gate_continues():
    rule = GateRule(2, -0.05)
    assert decide(rule, (-0.10, -0.10, 0.50)) == "continue"
    assert decide(rule, (-0.20, 0.00, 0.00)) == "continue"


def test_reject_requires_mean_and_win_gate_to_be_unreachable():
    assert decide(GateRule(2, -0.05), (0.10, 0.20, 0.30)) == "reject"


def test_nonfinite_or_empty_projection_continues():
    assert decide(GateRule(1, 0.0), ()) == "continue"
    assert decide(GateRule(1, 0.0), (float("nan"),)) == "continue"


def test_normalized_residual_uses_prefix_control_scale():
    pair = _pair("EXP-TRAIN", 1, prefix_delta=0.5, final_delta=-0.5)
    effect = PrefixEffect("EXP-TRAIN", 1, 0.25, 2.0, 2.5, 0.5, None, 0.25)

    assert normalized_residual(pair, effect) == -0.5


def test_sealed_campaign_never_enters_calibration_pool():
    training = _campaign("EXP-TRAIN", [(1, 0.0, -1.0)], passed=True)
    sealed = _campaign(
        "EXP-047",
        [(seed, 1.0, 1.0) for seed in range(2, 12)],
        passed=False,
        sealed=True,
    )

    decision = replay_holdout([training, sealed], sealed, 0.25)

    assert decision.calibration_experiments == ("EXP-TRAIN",)


def test_most_negative_training_residual_is_optimistic_bound():
    first = _campaign("EXP-A", [(1, 1.0, -1.0)], passed=True)
    second = _campaign("EXP-B", [(2, 1.0, 0.0)], passed=True)
    holdout = _campaign("EXP-H", [(3, 2.0, 2.0)], passed=False)

    decision = replay_holdout([first, second, holdout], holdout, 0.25)

    assert decision.optimistic_mean_delta == pytest.approx(0.0)


def test_repeated_holdout_topology_is_excluded_from_calibration():
    training = _campaign("EXP-TRAIN", [(9, 1.0, -1.0)], passed=True)
    holdout = _campaign("EXP-HOLD", [(9, 2.0, 2.0)], passed=False)

    decision = replay_holdout([training, holdout], holdout, 0.25)

    assert decision.decision == "continue"
    assert decision.calibration_experiments == ()


def test_rejected_final_passer_is_false_rejection():
    training = _campaign("EXP-TRAIN", [(1, 0.0, 0.0)], passed=False)
    holdout = _campaign("EXP-HOLD", [(2, 1.0, 1.0)], passed=True)

    decision = replay_holdout([training, holdout], holdout, 0.25)

    assert decision.decision == "reject"
    assert decision.false_rejection is True


def test_checkpoint_requires_utility_without_false_rejection():
    training = _campaign("EXP-TRAIN", [(1, -1.0, -1.0)], passed=True)
    loser = _campaign("EXP-LOSE", [(2, 1.0, 1.0)], passed=False)

    result = select_checkpoint([training, loser], (0.25,))

    assert result["selected_checkpoint"] == 0.25
    assert result["rejected_final_losers"] == 1


def test_zero_failure_exact_upper_bound():
    assert zero_failure_upper_95(10) == pytest.approx(1 - 0.05**0.1)
    assert zero_failure_upper_95(0) is None

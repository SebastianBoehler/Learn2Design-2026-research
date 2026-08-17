"""Conservative experiment-grouped replay of an early futility decision."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from statistics import fmean

from models import Campaign, GateRule, PairCurve
from prefixes import PrefixEffect, coarse_effect, fine_effect


@dataclass(frozen=True)
class ReplayDecision:
    experiment: str
    fraction: float
    decision: str
    optimistic_mean_delta: float | None
    attainable_wins: int | None
    final_passed: bool
    false_rejection: bool
    calibration_experiments: tuple[str, ...]


def decide(rule: GateRule, optimistic_deltas: tuple[float, ...]) -> str:
    """Reject only when both the mean and win-count gates are unreachable."""
    if not optimistic_deltas or any(not math.isfinite(value) for value in optimistic_deltas):
        return "continue"
    mean_unreachable = fmean(optimistic_deltas) > rule.mean_margin
    wins = sum(value < 0.0 for value in optimistic_deltas)
    wins_unreachable = wins < rule.required_wins
    return "reject" if mean_unreachable and wins_unreachable else "continue"


def normalized_residual(pair: PairCurve, effect: PrefixEffect) -> float:
    scale = abs(effect.control_loss)
    if scale == 0.0 or not math.isfinite(scale):
        raise ValueError("prefix control scale must be finite and nonzero")
    value = (pair.final_delta - effect.raw_delta) / scale
    if not math.isfinite(value):
        raise ValueError("normalized residual must be finite")
    return value


def _effect(pair: PairCurve, fraction: float, fine: bool) -> PrefixEffect | None:
    return fine_effect(pair, fraction) if fine else coarse_effect(pair, fraction)


def _continue(holdout: Campaign, fraction: float) -> ReplayDecision:
    return ReplayDecision(
        experiment=holdout.experiment,
        fraction=fraction,
        decision="continue",
        optimistic_mean_delta=None,
        attainable_wins=None,
        final_passed=holdout.passed,
        false_rejection=False,
        calibration_experiments=(),
    )


def replay_holdout(
    campaigns: list[Campaign],
    holdout: Campaign,
    fraction: float,
    fine: bool = False,
) -> ReplayDecision:
    """Calibrate on other nonsealed experiments and replay one whole campaign."""
    expected_pairs = None
    if holdout.experiment.startswith("EXP-047"):
        expected_pairs = 10
    elif holdout.experiment.startswith("EXP-049"):
        expected_pairs = 5
    elif re.match(r"EXP-\d{3}", holdout.experiment):
        expected_pairs = 3
    if (
        not holdout.pairs
        or len(holdout.pairs) < holdout.rule.required_wins
        or (expected_pairs is not None and len(holdout.pairs) != expected_pairs)
    ):
        return _continue(holdout, fraction)
    holdout_seeds = {pair.seed for pair in holdout.pairs}
    residuals: list[float] = []
    sources: set[str] = set()
    try:
        for campaign in campaigns:
            if campaign.sealed or campaign.experiment == holdout.experiment:
                continue
            eligible = [pair for pair in campaign.pairs if pair.seed not in holdout_seeds]
            if not eligible:
                continue
            campaign_residuals = []
            for pair in eligible:
                effect = _effect(pair, fraction, fine)
                if effect is None:
                    return _continue(holdout, fraction)
                campaign_residuals.append(normalized_residual(pair, effect))
            residuals.extend(campaign_residuals)
            sources.add(campaign.experiment)
        if not residuals:
            return _continue(holdout, fraction)
        optimistic_residual = min(residuals)
        projections = []
        for pair in holdout.pairs:
            effect = _effect(pair, fraction, fine)
            if effect is None or effect.control_loss == 0.0:
                return _continue(holdout, fraction)
            projected = effect.raw_delta + optimistic_residual * abs(effect.control_loss)
            if not math.isfinite(projected):
                return _continue(holdout, fraction)
            projections.append(projected)
    except (TypeError, ValueError):
        return _continue(holdout, fraction)
    projected_tuple = tuple(projections)
    outcome = decide(holdout.rule, projected_tuple)
    rejected = outcome == "reject"
    return ReplayDecision(
        experiment=holdout.experiment,
        fraction=fraction,
        decision=outcome,
        optimistic_mean_delta=fmean(projected_tuple),
        attainable_wins=sum(value < 0.0 for value in projected_tuple),
        final_passed=holdout.passed,
        false_rejection=rejected and holdout.passed,
        calibration_experiments=tuple(sorted(sources)),
    )


def select_checkpoint(
    campaigns: list[Campaign],
    fractions: tuple[float, ...],
    sealed_experiment: str = "EXP-047",
    fine: bool = False,
) -> dict[str, object]:
    """Select the earliest useful checkpoint with zero replayed false rejection."""
    checkpoint_rows = []
    selected = None
    for fraction in sorted(fractions):
        decisions = [replay_holdout(campaigns, campaign, fraction, fine) for campaign in campaigns]
        false_rejections = sum(row.false_rejection for row in decisions)
        sealed_false = sum(
            row.false_rejection
            for row in decisions
            if row.experiment.startswith(sealed_experiment)
        )
        rejected_losers = sum(
            row.decision == "reject" and not row.final_passed for row in decisions
        )
        final_winners = sum(row.final_passed for row in decisions)
        final_losers = len(decisions) - final_winners
        qualified = false_rejections == 0 and sealed_false == 0 and rejected_losers > 0
        checkpoint_rows.append(
            {
                "fraction": fraction,
                "qualified": qualified,
                "false_rejections": false_rejections,
                "sealed_false_rejections": sealed_false,
                "final_winners": final_winners,
                "continued_final_winners": final_winners - false_rejections,
                "final_losers": final_losers,
                "rejected_final_losers": rejected_losers,
                "continued_final_losers": final_losers - rejected_losers,
                "decisions": tuple(decisions),
            }
        )
        if selected is None and qualified:
            selected = fraction
    selected_row = next((row for row in checkpoint_rows if row["fraction"] == selected), None)
    return {
        "selected_checkpoint": selected,
        "rejected_final_losers": selected_row["rejected_final_losers"] if selected_row else 0,
        "campaign_count": len(campaigns),
        "checkpoints": tuple(checkpoint_rows),
    }


def zero_failure_upper_95(n: int) -> float | None:
    if n <= 0:
        return None
    return 1.0 - 0.05 ** (1.0 / n)

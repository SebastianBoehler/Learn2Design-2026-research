from pathlib import Path

import pytest

from models import PairCurve, RunCurve
from prefixes import coarse_effect, fine_effect


def _run(
    arm: str,
    *,
    curve: dict[float, float] | None = None,
    trace: tuple[dict[str, object], ...] = (),
    budget: float = 100.0,
) -> RunCurve:
    return RunCurve(
        path=Path(f"{arm}.json"),
        sha256=arm,
        experiment="EXP-TEST",
        seed=7,
        arm=arm,
        base_hash="same",
        budget_seconds=budget,
        final_loss=0.01,
        coarse_curve=curve or {},
        trace=trace,
    )


def _pair(control: RunCurve, candidate: RunCurve) -> PairCurve:
    return PairCurve("EXP-TEST", 7, control, candidate, -999.0)


def test_fine_effect_ignores_rows_after_cutoff():
    control = _run(
        "control",
        trace=(
            {"elapsed": 25.0, "best_feasible_loss": 4.0},
            {"elapsed": 26.0, "best_feasible_loss": 0.1},
        ),
    )
    candidate = _run(
        "candidate",
        trace=(
            {"elapsed": 25.0, "best_feasible_loss": 3.0},
            {"elapsed": 26.0, "best_feasible_loss": 0.1},
        ),
    )

    effect = fine_effect(_pair(control, candidate), 0.25)

    assert effect is not None
    assert effect.control_loss == 4.0
    assert effect.candidate_loss == 3.0


def test_missing_feasible_prefix_returns_none():
    pair = _pair(
        _run("control", curve={0.25: 3.0}),
        _run("candidate", curve={}),
    )

    assert coarse_effect(pair, 0.25) is None


def test_decreasing_trace_timestamps_fail_closed():
    control = _run(
        "control",
        trace=(
            {"elapsed": 20.0, "best_feasible_loss": 4.0},
            {"elapsed": 19.0, "best_feasible_loss": 3.0},
        ),
    )
    candidate = _run(
        "candidate", trace=({"elapsed": 20.0, "best_feasible_loss": 3.0},)
    )

    with pytest.raises(ValueError, match="monotone"):
        fine_effect(_pair(control, candidate), 0.25)


def test_nonpositive_loss_disables_log_ratio():
    pair = _pair(
        _run("control", trace=({"elapsed": 20.0, "best_feasible_loss": 2.0},)),
        _run("candidate", trace=({"elapsed": 20.0, "best_feasible_loss": 0.0},)),
    )

    effect = fine_effect(pair, 0.25)

    assert effect is not None
    assert effect.log_ratio is None


def test_normalized_delta_uses_prefix_control_scale():
    pair = _pair(
        _run("control", curve={0.5: 4.0}),
        _run("candidate", curve={0.5: 3.0}),
    )

    effect = coarse_effect(pair, 0.5)

    assert effect is not None
    assert effect.raw_delta == -1.0
    assert effect.normalized_delta == -0.25


def test_coarse_rejects_unfrozen_checkpoint():
    pair = _pair(
        _run("control", curve={0.2: 4.0}),
        _run("candidate", curve={0.2: 3.0}),
    )

    with pytest.raises(ValueError, match="coarse checkpoint"):
        coarse_effect(pair, 0.2)

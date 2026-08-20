import math

import pytest

from concept_lab.teaching_model import (
    OptimizerSnapshot,
    apply_reset,
    feasible_point,
    power_diagnostics,
    sensitivity_loss,
    sigmoid_map,
    teaching_surface,
    update_archive,
)


def _snapshot() -> OptimizerSnapshot:
    return OptimizerSnapshot(
        current=(1.1, -0.4),
        archive=(-0.8, 0.6),
        archive_loss=-0.42,
        first_moment=(0.3, -0.2),
        second_moment=(0.09, 0.04),
        step=37,
    )


def test_sigmoid_maps_midpoint_and_saturates_inside_bounds() -> None:
    assert sigmoid_map(0, 10, 20) == pytest.approx(15)
    assert 10 < sigmoid_map(-1000, 10, 20) < 10 + 1e-12
    assert 20 - 1e-12 < sigmoid_map(1000, 10, 20) < 20


def test_sigmoid_rejects_reversed_bounds() -> None:
    with pytest.raises(ValueError, match="lower"):
        sigmoid_map(0, 2, 1)


def test_loss_and_power_feasibility_are_independent() -> None:
    assert sensitivity_loss([-1.0, 0.0, 0.5]) == pytest.approx(-1 / 6)
    penalty, feasible = power_diagnostics([0.4, 1.0, 1.5])
    assert penalty == pytest.approx((0.5 / 1.5))
    assert feasible is False

    zero_penalty, still_infeasible = power_diagnostics([1.5], penalty_kind="zero")
    assert zero_penalty == 0
    assert still_infeasible is False


def test_teaching_surface_is_finite_and_mask_is_physical_not_box_only() -> None:
    assert math.isfinite(teaching_surface(-0.8, 0.6))
    assert feasible_point(-0.8, 0.6)
    assert not feasible_point(1.8, 1.6)
    assert not feasible_point(3.0, 0.0)


@pytest.mark.parametrize(
    ("action", "current", "moments", "step"),
    [
        ("continue", (1.1, -0.4), ((0.3, -0.2), (0.09, 0.04)), 37),
        ("reset-current", (1.1, -0.4), ((0.0, 0.0), (0.0, 0.0)), 0),
        ("reanchor-archive", (-0.8, 0.6), ((0.0, 0.0), (0.0, 0.0)), 0),
    ],
)
def test_reset_actions_preserve_archive(action, current, moments, step) -> None:
    result = apply_reset(_snapshot(), action)
    assert result.current == current
    assert (result.first_moment, result.second_moment) == moments
    assert result.step == step
    assert result.archive == (-0.8, 0.6)
    assert result.archive_loss == pytest.approx(-0.42)


def test_infeasible_transit_never_replaces_feasible_archive() -> None:
    state = _snapshot()

    result = update_archive(state, proposal=(1.8, 1.6), proposal_loss=-3.0)

    assert result.archive == state.archive
    assert result.archive_loss == state.archive_loss


def test_better_feasible_proposal_replaces_archive() -> None:
    state = _snapshot()

    result = update_archive(state, proposal=(-0.5, 0.4), proposal_loss=-0.8)

    assert result.archive == (-0.5, 0.4)
    assert result.archive_loss == pytest.approx(-0.8)

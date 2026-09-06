import numpy as np
import pytest

from lab.analysis.exp078 import summarize_topology
from lab.experiments.exp078.gates import check_center_replay
from lab.experiments.exp078.landscape import action_point, simplex_grid, simplex_point


def test_simplex_grid_is_the_frozen_fifteen_point_action_triangle() -> None:
    grid = simplex_grid()

    assert len(grid) == 15
    assert grid[0] == (0.0, 0.0)
    assert set(grid) >= {(1.0, 0.0), (0.0, 1.0), (0.5, 0.25)}
    assert all(alpha >= 0 and beta >= 0 and alpha + beta <= 1 for alpha, beta in grid)


def test_simplex_point_uses_current_archive_and_rescue_barycentric_weights() -> None:
    current = np.array([0.2, 0.8])
    archive = np.array([0.6, 0.4])
    rescue = np.array([1.0, 0.0])

    actual = simplex_point(current, archive, rescue, alpha=0.25, beta=0.5)

    np.testing.assert_allclose(actual, np.array([0.7, 0.3]))


def test_center_replay_requires_loss_feasibility_and_full_gradient() -> None:
    check_center_replay(
        observed_loss=4.0,
        observed_feasible=True,
        observed_grad=np.array([0.1, -0.2]),
        expected_loss=4.0,
        expected_feasible=True,
        expected_grad=np.array([0.1, -0.2]),
    )

    with pytest.raises(RuntimeError, match="gradient"):
        check_center_replay(
            observed_loss=4.0,
            observed_feasible=True,
            observed_grad=np.array([0.1, -0.3]),
            expected_loss=4.0,
            expected_feasible=True,
            expected_grad=np.array([0.1, -0.2]),
        )


def test_action_point_preserves_exact_vertices_without_a_round_trip() -> None:
    current = np.array([-40.0, 2.0])
    archive = np.array([3.0, -41.0])
    rescue = np.array([7.0, 8.0])

    np.testing.assert_array_equal(action_point(current, archive, rescue, alpha=0.0, beta=0.0), current)
    np.testing.assert_array_equal(action_point(current, archive, rescue, alpha=1.0, beta=0.0), archive)
    np.testing.assert_array_equal(action_point(current, archive, rescue, alpha=0.0, beta=1.0), rescue)


def test_summary_selects_only_the_best_feasible_point() -> None:
    row = {"topology_seed": 7, "status": "success", "observations": [
        {"loss": 1.0, "feasible": False, "alpha_archive": 0.0, "beta_rescue": 0.0,
         "weight_current": 1.0, "delta_from_center": 0.0},
        {"loss": 2.0, "feasible": True, "alpha_archive": 1.0, "beta_rescue": 0.0,
         "weight_current": 0.0, "delta_from_center": 1.0},
    ]}

    summary = summarize_topology(row)

    assert summary["best_feasible"]["loss"] == 2.0
    assert summary["feasible_points"] == 1

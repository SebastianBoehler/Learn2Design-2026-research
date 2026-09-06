import pytest

from lab.experiments.exp079.features import feasibility_boundary_distance
from lab.experiments.exp079.protocol import STARTS, TOPOLOGY_SEEDS, task_id, task_matrix


def test_frozen_matrix_contains_five_common_starts_for_each_topology() -> None:
    matrix = task_matrix()

    assert len(matrix) == 25
    assert len(TOPOLOGY_SEEDS) == 5
    assert [start.name for start in STARTS] == [
        "current", "archive", "rescue", "archive-rescue-midpoint", "balanced-interior"
    ]
    assert [(start.alpha_archive, start.beta_rescue) for start in STARTS] == [
        (0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (0.5, 0.5), (0.25, 0.25)
    ]
    assert len({task_id(seed, start.name) for seed, start in matrix}) == 25


def test_boundary_distance_uses_nearest_opposite_feasibility_grid_point() -> None:
    observations = [
        {"alpha_archive": 0.0, "beta_rescue": 0.0, "feasible": True},
        {"alpha_archive": 0.25, "beta_rescue": 0.0, "feasible": True},
        {"alpha_archive": 0.0, "beta_rescue": 0.25, "feasible": False},
    ]

    distance = feasibility_boundary_distance(observations, alpha_archive=0.0, beta_rescue=0.0)

    assert distance == pytest.approx(0.25)

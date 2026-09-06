from lab.experiments.exp080.protocol import (
    ACTIONS,
    BUDGET_SECONDS,
    STATE_MODES,
    TOPOLOGY_SEEDS,
    task_matrix,
)

from lab.experiments.exp080.inputs import load_historical_inputs


def test_frozen_matrix_crosses_action_and_optimizer_state() -> None:
    matrix = task_matrix()

    assert TOPOLOGY_SEEDS == (174, 176)
    assert ACTIONS == ("archive", "rescue")
    assert STATE_MODES == ("reset", "retained")
    assert BUDGET_SECONDS == 240
    assert matrix == tuple(
        (topology, action, state_mode)
        for topology in TOPOLOGY_SEEDS
        for state_mode in STATE_MODES
        for action in ACTIONS
    )


def test_historical_inputs_reconstruct_exact_action_parameters() -> None:
    inputs = load_historical_inputs(174)

    assert inputs["fork_state_fingerprint"] == (
        "9dafada453df1bf59459296e3d2eff4d47197d47377259fb65d761118947d057"
    )
    assert inputs["optimizer_leaf_count"] == 3
    assert inputs["action_params_hashes"] == {
        "archive": "3e90efa85581691d1eb46a602427650f7ac17c8b898422832eebf758202d4a93",
        "rescue": "2f3a647332256fda5484ef2a93624511737e03bfcb7f6104802efa7350011898",
    }

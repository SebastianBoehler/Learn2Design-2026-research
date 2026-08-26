from __future__ import annotations

import numpy as np
import pytest

from lab.active_trajectory.features import FEATURE_NAMES, build_causal_features
from lab.active_trajectory.protocol import (
    ACTIONS,
    ARCHIVE_RESET,
    CONTINUE,
    ROLE_PRIOR_RESCUE,
    ActionToken,
    Trajectory,
    validate_trajectory,
)


def _snapshot() -> dict[str, float]:
    return {
        "clock_fraction": 0.35,
        "current_archive_loss_gap": 0.4,
        "short_improvement": -0.02,
        "long_improvement": -0.3,
        "short_feasibility_fraction": 0.75,
        "long_feasibility_fraction": 0.5,
        "current_to_archive_l2": 2.0,
        "gradient_norm": 1.5,
        "update_norm": 0.25,
        "raw_gradient_update_cosine": 0.2,
        "descent_alignment": -0.2,
        "adam_first_moment_norm": 0.8,
        "adam_second_moment_norm": 1.2,
        "prior_archive_improvement": -0.1,
    }


def test_action_grammar_is_exact_and_round_trips() -> None:
    assert ACTIONS == (
        "continue",
        "reset-current",
        "archive-reset",
        "role-prior-rescue",
    )
    trajectory = Trajectory(
        (ActionToken(CONTINUE, 1), ActionToken(ARCHIVE_RESET, 2))
    )
    validate_trajectory(trajectory, remaining_micro_windows=8)
    assert Trajectory.from_dict(trajectory.as_dict()) == trajectory


def test_trajectory_rejects_more_than_three_tokens() -> None:
    tokens = tuple(ActionToken(CONTINUE, 1) for _ in range(4))
    with pytest.raises(ValueError, match="one to three"):
        validate_trajectory(Trajectory(tokens), remaining_micro_windows=8)


@pytest.mark.parametrize(
    ("trajectory", "remaining", "message"),
    [
        (Trajectory((ActionToken("unknown", 1),)), 8, "unknown action"),
        (Trajectory((ActionToken(CONTINUE, 3),)), 8, "duration"),
        (Trajectory((ActionToken(CONTINUE, 4), ActionToken(ARCHIVE_RESET, 4))), 4, "remaining"),
        (Trajectory((ActionToken(ROLE_PRIOR_RESCUE, 1),)), True, "remaining"),
    ],
)
def test_trajectory_rejects_invalid_tokens(
    trajectory: Trajectory, remaining: object, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        validate_trajectory(trajectory, remaining_micro_windows=remaining)  # type: ignore[arg-type]


def test_features_follow_frozen_order() -> None:
    snapshot = _snapshot()
    encoded = build_causal_features(snapshot)
    assert encoded.dtype == np.float32
    assert encoded.shape == (len(FEATURE_NAMES),)
    assert encoded.tolist() == pytest.approx([snapshot[name] for name in FEATURE_NAMES])


def test_features_reject_boolean_numeric_values() -> None:
    snapshot = _snapshot() | {"gradient_norm": True}
    with pytest.raises(ValueError, match="gradient_norm"):
        build_causal_features(snapshot)


def test_features_reject_noncausal_and_sign_inconsistent_values() -> None:
    with pytest.raises(ValueError, match="future_loss"):
        build_causal_features(_snapshot() | {"future_loss": 0.0})
    with pytest.raises(ValueError, match="descent_alignment"):
        build_causal_features(_snapshot() | {"descent_alignment": 0.2})

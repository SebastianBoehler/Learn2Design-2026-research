import pytest

from protocol import CANDIDATE, CONTROL
from timing_validation import second_timing_exact


@pytest.mark.parametrize("arm,target", [(CONTROL, 0.60), (CANDIDATE, 0.80)])
def test_second_timing_matches_frozen_arm(arm, target):
    row = {
        "arm": arm,
        "reset_events": [
            {},
            {
                "target_fraction": target,
                "observed_fraction": target + 0.001,
                "timing_action": "fixed",
            },
        ],
    }
    assert second_timing_exact(row)


def test_candidate_cannot_act_at_control_time():
    row = {
        "arm": CANDIDATE,
        "reset_events": [
            {},
            {
                "target_fraction": 0.60,
                "observed_fraction": 0.601,
                "timing_action": "fixed",
            },
        ],
    }
    assert not second_timing_exact(row)

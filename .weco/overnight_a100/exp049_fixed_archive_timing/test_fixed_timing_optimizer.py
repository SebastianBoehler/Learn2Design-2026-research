import pytest

from fixed_timing_optimizer import make_algorithm
from protocol import CANDIDATE, CONTROL, SECOND_FRACTIONS


def test_arm_maps_to_only_second_treatment_difference():
    control = make_algorithm(CONTROL)
    candidate = make_algorithm(CANDIDATE)
    assert control.first_fraction == candidate.first_fraction == 0.20
    assert control.second_fraction == SECOND_FRACTIONS[CONTROL] == 0.60
    assert candidate.second_fraction == SECOND_FRACTIONS[CANDIDATE] == 0.80


def test_unknown_arm_fails_closed():
    with pytest.raises(ValueError, match="unknown EXP-049 arm"):
        make_algorithm("dynamic")

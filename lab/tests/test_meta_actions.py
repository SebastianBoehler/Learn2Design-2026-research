import numpy as np
import pytest
from lab.meta_actions import gradient_update_cosine, prepare_action_starts
from lab.tests.test_meta_action_contract import setup


def test_geometry_sign_and_large_finite_values():
    assert gradient_update_cosine([1., 0.], [-1., 0.]) == -1.
    assert gradient_update_cosine([1e300, 0.], [1e300, 0.]) == 1.
    assert gradient_update_cosine([1., 0.], [0., 1.]) == 0.
    assert gradient_update_cosine([0., 0.], [1., 0.]) is None


@pytest.mark.parametrize('g,u', [([], []), ([1.], [1., 2.]), ([float('nan')], [1.])])
def test_invalid_geometry_rejected(g, u):
    with pytest.raises(ValueError):
        gradient_update_cosine(g, u)


def test_fork_actions_are_distinct_copies_even_for_rescue_fixed_point():
    objective, artifact = setup()
    current, archive = np.array([0., 40.]), np.array([1., 3.])
    starts, metadata = prepare_action_starts(objective, current, archive, artifact)
    np.testing.assert_array_equal(starts['archive-reset'], archive)
    np.testing.assert_array_equal(starts['role-prior-rescue'], current)
    assert metadata['rescue_available'] is True
    assert metadata['rescue_replay']['updated_count'] == 0
    assert metadata['action_start_hashes']['archive-reset'] != metadata['action_start_hashes']['role-prior-rescue']
    starts['archive-reset'][0] = 99.
    starts['role-prior-rescue'][0] = 99.
    assert archive[0] == 1. and current[0] == 0.

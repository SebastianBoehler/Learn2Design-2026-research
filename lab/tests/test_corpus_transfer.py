import numpy as np
import pytest

from lab.corpus_transfer import transfer_donor


def test_identity_transfer_preserves_joint_vector_exactly():
    donor = [.123456789, .987654321]
    roles = [['a1', 'x'], ['a2', 'x']]
    result, record = transfer_donor(donor, [[0, 0], [1, 1]], roles,
                                    [.5, .5], [[0, 0], [1, 1]], roles)
    np.testing.assert_array_equal(result, donor)
    assert record['matched_fraction'] == 1


def test_reordered_and_changed_bounds_preserve_normalized_values():
    result, record = transfer_donor([.25, .8], [[0, 0], [1, 1]], [['a', 'x'], ['b', 'y']],
                                    [50, 0], [[0, -10], [100, 10]], [['b', 'y'], ['a', 'x']])
    np.testing.assert_array_equal(result, [80, -5])
    assert record['matches'][0]['donor_index'] == 1


def test_coordinate_names_are_not_collapsed_and_unmatched_start_is_retained():
    result, record = transfer_donor([.2], [[0], [1]], [['a1', 'x']],
                                    [.7], [[0], [1]], [['a2', 'x']])
    np.testing.assert_array_equal(result, [.7])
    assert record['matched_fraction'] == 0


def test_duplicate_roles_are_rejected():
    with pytest.raises(ValueError, match='ambiguous'):
        transfer_donor([.2, .3], [[0, 0], [1, 1]], [['a', 'x'], ['a', 'x']],
                       [.7], [[0], [1]], [['a', 'x']])

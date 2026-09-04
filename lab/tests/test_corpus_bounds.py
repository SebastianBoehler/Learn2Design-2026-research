import numpy as np
import pytest

from lab.corpus_bounds import prepare_bounded_donor


def test_audited_roundoff_is_corrected_with_provenance_without_mutation():
    values = np.array([-1e-12, 200 + 2e-10])
    before = values.copy()
    result, record = prepare_bounded_donor(values, [[0, .01], [1, 200]])
    np.testing.assert_array_equal(result, [0, 200])
    np.testing.assert_array_equal(values, before)
    assert [x['index'] for x in record['corrections']] == [0, 1]
    assert record['feasibility_revalidated'] is False


def test_large_violation_is_not_silently_clipped():
    with pytest.raises(ValueError, match='audited'):
        prepare_bounded_donor([-4e-12], [[0], [1]])


def test_valid_donor_is_preserved():
    result, record = prepare_bounded_donor([.2, .7], [[0, 0], [1, 1]])
    np.testing.assert_array_equal(result, [.2, .7])
    assert record['corrections'] == []


@pytest.mark.parametrize('values,bounds', [([float('nan')], [[0], [1]]),
                                         ([0], [[1], [1]]),
                                         ([0, 1], [[0], [1]])])
def test_invalid_contract_rejected(values, bounds):
    with pytest.raises(ValueError):
        prepare_bounded_donor(values, bounds)

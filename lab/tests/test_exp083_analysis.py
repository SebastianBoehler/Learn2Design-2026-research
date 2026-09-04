import pytest

from lab.analysis.exp083 import first_difference


def test_gradient_can_diverge_before_parameters():
    a = [{'eval_count': 1, 'params': 'same', 'grad': 'a'},
         {'eval_count': 2, 'params': 'a', 'grad': 'a'}]
    b = [{'eval_count': 1, 'params': 'same', 'grad': 'b'},
         {'eval_count': 2, 'params': 'b', 'grad': 'b'}]
    assert first_difference(a, b, 'grad') == 1
    assert first_difference(a, b, 'params') == 2
    assert first_difference(a, a, 'params') is None


def test_refuses_misaligned_evaluations():
    with pytest.raises(ValueError, match='unaligned'):
        first_difference([{'eval_count': 1}], [{'eval_count': 2}], 'loss')

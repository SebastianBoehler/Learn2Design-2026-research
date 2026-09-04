import pytest

from lab.basin_selection import select_chain


def test_feasible_result_beats_lower_infeasible_loss():
    rows = [{'best_feasible_loss': None, 'best_finite_loss': -10},
            {'best_feasible_loss': 2, 'best_finite_loss': 1},
            {'best_feasible_loss': 1, 'best_finite_loss': 0},
            {'best_feasible_loss': None, 'best_finite_loss': None}]
    index, record = select_chain(rows)
    assert index == 2
    assert record['selection_basis'] == 'feasible_loss'


def test_infeasible_screen_has_explicit_finite_loss_order_and_stable_tie():
    rows = [{'best_feasible_loss': None, 'best_finite_loss': x} for x in [2, 1, 1, None]]
    index, record = select_chain(rows)
    assert index == 1
    assert record['all_screened_chains_infeasible']


def test_no_finite_chain_is_an_error():
    with pytest.raises(ValueError, match='no finite'):
        select_chain([{'best_feasible_loss': None, 'best_finite_loss': None}] * 4)

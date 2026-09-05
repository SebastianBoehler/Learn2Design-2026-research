import pytest

from lab.analysis.parallel_depth import readouts


def event(seconds, losses, feasible):
    return dict(seconds=seconds, losses=losses, feasible=feasible)


def test_readouts_do_not_leak_future_or_infeasible_losses():
    trace = [event(3600, [5., -99.], [True, False]),
             event(3601, [4., 3.], [True, True]),
             event(14400, [2., 1.], [True, True])]
    rows = readouts(trace, 2, 6, 14400.1)
    assert [r['chain_best'] for r in rows] == [[5., None], [4., 3.], [2., 1.]]
    assert [r['evaluations'] for r in rows] == [2, 4, 6]


@pytest.mark.parametrize('trace,count,elapsed', [
    ([event(1, [1.], [True])], 1, 14399),
    ([event(1, [1.], [True])], 2, 14400),
    ([event(7200, [1.], [True]), event(3599, [0.], [True])], 2, 14400),
    ([event(14401, [1.], [True])], 1, 14401),
    ([event(1, [None], [True])], 1, 14400),
])
def test_invalid_or_partial_evidence_is_rejected(trace, count, elapsed):
    with pytest.raises(ValueError):
        readouts(trace, 1, count, elapsed)


def test_no_feasible_point_is_explicitly_missing():
    rows = readouts([event(8000, [None], [False])], 1, 1, 14400)
    assert all(row['best_feasible_loss'] is None for row in rows)
    assert [row['evaluations'] for row in rows] == [0, 0, 1]

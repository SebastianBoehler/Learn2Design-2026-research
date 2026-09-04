import pytest
from lab.experiments.exp084 import protocol


def test_fixed_three_arm_groups_fit_twelve_science_hours():
    rows = protocol.tasks()
    assert len(rows) == 12
    assert len(set(rows)) == 12
    assert len(rows) * protocol.BUDGET_SECONDS == 12 * 3600
    for topology in protocol.TOPOLOGIES:
        group = [r for r in rows if r[0] == topology]
        assert {r[3] for r in group} == set(protocol.ARMS)
        assert len({r[1:3] for r in group}) == 1
        assert group[0][1] != group[0][2]


def test_unregistered_task_is_rejected():
    with pytest.raises(ValueError, match='outside'):
        protocol.task_id(340, 84101, 84201, 'new-arm')

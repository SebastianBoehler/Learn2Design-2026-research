"""The reserved crossover must fit completely and never become a partial panel."""
from datetime import datetime
import pytest


def test_fixed_assignments_and_exact_reserved_groups():
    from lab.reset_age.panel_schedule import assignment
    assert [assignment('a',i) for i in range(5)] == [
        (1000001,'rank4_reset_age'),(1000002,'rank4'),(1000003,'rank4_reset_age'),
        (1000004,'rank4'),(1000005,'rank4_reset_age')]
    assert all(assignment('a',i)[1]!=assignment('b',i)[1] for i in range(5))
    with pytest.raises(ValueError):assignment('c',0)
    with pytest.raises(ValueError):assignment('a',5)


def test_admission_binds_entire_remaining_panel_and_observed_transitions():
    from lab.reset_age.panel_schedule import require_remaining
    require_remaining(0,datetime.fromisoformat('2026-09-10T10:15:00+02:00'))
    with pytest.raises(RuntimeError):
        require_remaining(0,datetime.fromisoformat('2026-09-10T10:15:01+02:00'))
    require_remaining(1,datetime.fromisoformat('2026-09-10T14:30:00+02:00'))
    with pytest.raises(RuntimeError):
        require_remaining(1,datetime.fromisoformat('2026-09-10T14:30:01+02:00'))
    with pytest.raises(RuntimeError):
        require_remaining(1,datetime.fromisoformat('2026-09-10T14:20:00+02:00'),[900])
    require_remaining(4,datetime.fromisoformat('2026-09-11T03:00:00+02:00'))
    with pytest.raises(RuntimeError):
        require_remaining(4,datetime.fromisoformat('2026-09-11T03:00:01+02:00'))


def test_five_minute_scoring_skew_is_a_hard_boundary():
    from lab.reset_age.panel_schedule import validate_starts
    a='2026-09-10T09:45:00+02:00'
    assert validate_starts(a,'2026-09-10T09:50:00+02:00')==300
    with pytest.raises(ValueError):validate_starts(a,'2026-09-10T09:50:01+02:00')
    with pytest.raises(ValueError):validate_starts(a,'2026-09-10T09:50:00')

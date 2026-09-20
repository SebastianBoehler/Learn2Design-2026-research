"""Confirmation coordination is charged to the unchanged public Objective clock."""
import time
import pytest


def test_confirmation_cannot_construct_an_objective_without_its_coordinator():
    from lab.reset_age.objective import objective_factory
    with pytest.raises(ValueError,match='coordinator'):
        objective_factory('confirmation',0)


def test_peer_synchronization_runs_after_the_public_clock_starts(monkeypatch):
    from lab.reset_age.objective import objective_factory
    from lab.reset_age import deadline
    monkeypatch.setattr(deadline,'require_score_admission',lambda *args:None)
    def coordinate(start):
        assert obj._start_time is not None
        assert start == obj.scoring_started_at
        time.sleep(.01)
        return {'paired_start_verified':True}
    cls = objective_factory('confirmation',0,panel_start=coordinate)
    obj = cls.__new__(cls)
    obj._start_time, obj._time_offset = None, 0.
    obj.start_logging()
    assert obj.time_elapsed >= .01
    assert obj.panel_coordination == {'paired_start_verified':True}

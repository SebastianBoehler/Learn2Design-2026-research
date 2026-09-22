"""A full scored arm must activate its registered selection intervention."""
import pytest
from lab.maturation_search import solver
from lab.maturation_search.validate import complete_mechanism


@pytest.mark.parametrize('phase', [0, 1])
def test_inactive_policy_is_not_a_valid_full_comparison(monkeypatch, phase):
    monkeypatch.setattr(solver, 'validate', lambda *args: {'phase': phase})
    with pytest.raises(ValueError, match='did not activate'):
        complete_mechanism(None, None)


def test_completed_activation_retains_replay_report(monkeypatch):
    report = {'phase': 2, 'waves': 2000}
    monkeypatch.setattr(solver, 'validate', lambda *args: report)
    assert complete_mechanism(None, None) == report

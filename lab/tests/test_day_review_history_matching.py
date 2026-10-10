"""Repeated batches must keep exact values, feasibility, clocks and order."""
import numpy as np
import pytest

from lab.day_review_20261010.history_matching import observed_in_order
from lab.day_review_20261010.worker import start_allowed

from lab.day_review_20261010 import qualification_evidence as evidence


def encoded(values):
    return dict(values=values.tolist(), status=np.full(values.shape, 'finite').tolist())


def fixture():
    a = np.arange(16, dtype=float).reshape(8, 2)
    b, c = a + 100, a + 200
    histories = dict(params_history=[b, c, a, b, c],
        loss_history=[np.arange(8, dtype=float)] * 5,
        is_feasible_history=[np.ones(8, bool)] * 5, time_steps=[1, 2, 3, 4, 5])
    observation = dict(parameters=encoded(np.concatenate([a, b, c])),
        losses=encoded(np.tile(np.arange(8, dtype=float), 3)),
        feasible=[True] * 24, candidate_ids=list(range(24)), objective_seconds=5)
    return histories, observation


def match(histories, observation):
    return observed_in_order(observation, histories, evidence.history_index(histories),
                             evidence.array, evidence.matched_call)


def test_repeated_exact_batches_use_later_ordered_occurrences():
    histories, observation = fixture()
    assert list(match(histories, observation)) == list(range(24))


@pytest.mark.parametrize('change', ['loss', 'feasible', 'clock', 'order', 'cardinality'])
def test_invalid_observation_is_still_rejected(change):
    histories, observation = fixture()
    if change == 'loss':
        observation['losses']['values'][9] += 1
    elif change == 'feasible':
        observation['feasible'][9] = False
    elif change == 'clock':
        observation['objective_seconds'] = 4
    elif change == 'order':
        histories['params_history'][3:5] = histories['params_history'][3:5][::-1]
    else:
        observation['candidate_ids'].pop()
    with pytest.raises(ValueError):
        match(histories, observation)


def test_new_later_start_policy_preserves_old_cutoff():
    now = '2026-10-10T17:00:00Z'
    assert start_allowed(dict(kind='science', latest_start_utc=None), now)
    assert not start_allowed(dict(kind='science', latest_start_utc='2026-10-10T14:15:00Z'), now)

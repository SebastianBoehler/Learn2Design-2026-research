import copy

import pytest

from lab.scalar_trace import capture


class Objective:
    def __init__(self):
        self.eval_count = 0
        self.time_elapsed = 60.
        self.time_steps = []
        self.budget_exceeded = False
        self.result = (2., object(), {'is_feasible': True})

    def value_and_grad_aux(self, params):
        if not self.budget_exceeded:
            self.eval_count += 1
            self.time_steps.append(self.time_elapsed)
        return self.result


def test_exact_returns_admission_and_checkpoint_without_extra_evaluations():
    obj, saved = Objective(), []
    with capture(obj, lambda row: saved.append(copy.deepcopy(row))) as trace:
        assert obj.value_and_grad_aux(None) is obj.result
        obj.budget_exceeded = True
        assert obj.value_and_grad_aux(None) is obj.result
    assert obj.eval_count == 1
    assert len(trace) == 1
    assert saved[0]['trace'] == trace
    assert 'value_and_grad_aux' not in vars(obj)


def test_storage_error_propagates_and_restores_existing_override():
    obj = Objective()
    override = obj.value_and_grad_aux
    obj.value_and_grad_aux = override

    def fail(row):
        raise OSError('disk full')

    with pytest.raises(OSError, match='disk full'):
        with capture(obj, fail):
            obj.value_and_grad_aux(None)
    assert obj.value_and_grad_aux is override

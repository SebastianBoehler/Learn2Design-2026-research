"""The warmup recorder never starts the scientific clock or evaluates."""
import pytest
from lab.experiments.exp084.shared import observe_warmup


class Objective:
    eval_count = 0

    def warmup_value_and_grad_aux(self):
        return 'compiled'


def test_warmup_boundary_is_persisted():
    objective, rows = Objective(), []
    observe_warmup(objective, rows.append)
    assert objective.warmup_value_and_grad_aux() == 'compiled'
    assert rows[0]['objective_evaluations'] == 0
    assert rows[0]['wall_seconds'] >= 0
    objective.eval_count = 1
    with pytest.raises(ValueError, match='after evaluation'):
        objective.warmup_value_and_grad_aux()
    assert len(rows) == 1

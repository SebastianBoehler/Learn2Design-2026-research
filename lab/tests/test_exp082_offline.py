import copy

import pytest

from lab.analysis.exp082 import validate_trace


def _trace():
    return {
        "status": "success", "budget_seconds": 10, "scored_seconds": 10.1,
        "eval_count": 3, "best_feasible_loss": 1.0,
        "trace": [
            {"eval_count": 1, "elapsed_seconds": 1, "loss": -5.0,
             "feasible": False, "best_feasible_loss": 2.0},
            {"eval_count": 2, "elapsed_seconds": 3, "loss": 1.0,
             "feasible": True, "best_feasible_loss": 1.0},
            {"eval_count": 3, "elapsed_seconds": 9, "loss": 1.0,
             "feasible": True, "best_feasible_loss": 1.0},
        ],
    }


def test_incumbent_ignores_infeasible_loss_and_uses_first_attainment():
    result = validate_trace(_trace(), 10, inherited=2.0)
    assert result["best_feasible_loss"] == 1.0
    assert result["time_to_best_seconds"] == 3
    assert result["feasible_count"] == 2


@pytest.mark.parametrize("mutation", [
    {"best_feasible_loss": 0.5},
    {"scored_seconds": float("nan")},
    {"scored_seconds": 9.9},
    {"eval_count": 4},
])
def test_rejects_false_terminal_summary(mutation):
    row = _trace()
    row.update(mutation)
    with pytest.raises(ValueError):
        validate_trace(row, 10, inherited=2.0)


@pytest.mark.parametrize("mutation", [
    {"elapsed_seconds": 11},
    {"elapsed_seconds": 0},
    {"loss": None},
    {"feasible": "true"},
    {"best_feasible_loss": 0.0},
])
def test_rejects_invalid_or_out_of_budget_trace(mutation):
    row = copy.deepcopy(_trace())
    row["trace"][1].update(mutation)
    with pytest.raises(ValueError):
        validate_trace(row, 10, inherited=2.0)

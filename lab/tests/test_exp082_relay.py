import inspect

import numpy as np

from lab.experiments.exp082 import optimizers
from lab.experiments.exp082.optimizers import Incumbent


def test_incumbent_preserves_finite_feasible_archive() -> None:
    incumbent = Incumbent(3.0, np.array([1.0]))
    assert incumbent.consider(2.0, np.array([2.0]), True) is True
    assert incumbent.consider(1.0, np.array([3.0]), False) is False
    assert incumbent.consider(float("nan"), np.array([4.0]), True) is False
    assert incumbent.loss == 2.0
    np.testing.assert_array_equal(incumbent.params, np.array([2.0]))


def test_relay_uses_logged_objective_path_without_raw_callable() -> None:
    source = inspect.getsource(optimizers)
    assert ".value_and_grad_aux(" in source
    assert ".value_function(" not in source
    assert ".log_evaluation(" not in source
    assert "objective.start_logging()" in source

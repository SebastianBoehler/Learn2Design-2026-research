import io
import json
from types import SimpleNamespace

import numpy as np

from lab.valley.evaluator import Batch
from lab.valley.lanes import Lane
from lab.valley.runner import Run
from lab.valley.step import ValleyStep


def test_query_log_has_native_boolean_and_excludes_nonfinite_best():
    lane = Lane(0, np.zeros(2), ValleyStep(2), np.random.default_rng(42), 0.)
    run = Run(SimpleNamespace(), dict(phase_log=[], curve=[], curve_queries=[]))
    rows = iter([Batch(np.zeros((1, 2)), np.array([3.]), np.ones((1, 2)),
                       np.array([3.]), np.zeros(1), np.array([True]), 1., 1., .5, .01, 0.),
                 Batch(np.ones((1, 2)), np.array([-np.inf]), np.ones((1, 2)),
                       np.array([-np.inf]), np.zeros(1), np.array([True]), 2., 2., .5, .01, 0.),
                 Batch(np.ones((1, 2)), np.array([2.]), np.ones((1, 2)),
                       np.array([2.]), np.zeros(1), np.array([True]), 3., 3., .5, .01, 0.)])
    run.evaluator = SimpleNamespace(evaluate=lambda coordinates: next(rows))
    log = io.StringIO()
    run.query([lane], log)
    run.query([lane], log)
    run.query([lane], log)
    observed = [json.loads(line) for line in log.getvalue().splitlines()]
    assert observed[1]["accepted"] is False
    assert observed[2]["accepted"] is True
    assert run.best.sensitivity == 2.
    assert run.curve_queries == [[1, 3.], [3, 2.]]

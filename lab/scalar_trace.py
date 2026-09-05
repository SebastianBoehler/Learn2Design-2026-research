"""Capture accepted scalar calls without editing the submitted optimizer."""
from contextlib import contextmanager
import math

import numpy as np


@contextmanager
def capture(objective, persist):
    original = objective.value_and_grad_aux
    had_override = 'value_and_grad_aux' in vars(objective)
    trace = []
    checkpoint_at = 60.

    def evaluate(params):
        nonlocal checkpoint_at
        before = objective.eval_count
        result = original(params)
        accepted = objective.eval_count - before
        if accepted == 0 and objective.budget_exceeded:
            return result
        if accepted != 1:
            raise ValueError('invalid scalar evaluation accounting')
        loss, _, aux = result
        value = float(np.asarray(loss))
        feasible = bool(np.asarray(aux['is_feasible'])) and math.isfinite(value)
        trace.append({'seconds': float(np.asarray(objective.time_steps[-1]).reshape(-1)[-1]),
                      'losses': [value if math.isfinite(value) else None],
                      'feasible': [feasible]})
        if objective.time_elapsed >= checkpoint_at:
            persist({'status': 'partial', 'trace': trace,
                     'eval_count': objective.eval_count,
                     'scored_seconds': float(objective.time_elapsed)})
            checkpoint_at = float(objective.time_elapsed) + 60.
        return result

    objective.value_and_grad_aux = evaluate
    try:
        yield trace
    finally:
        if had_override:
            objective.value_and_grad_aux = original
        else:
            del objective.value_and_grad_aux

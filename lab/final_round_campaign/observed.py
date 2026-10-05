"""Public Objective observation without a method-specific search-state schema."""
from datetime import datetime, timezone
import time


class ObservedObjective:
    """Preserve nominal schedules while taking an explicitly registered prefix."""

    _evaluations = frozenset(('value', 'value_aux', 'value_and_grad',
        'value_and_grad_aux', 'grad', 'hessian', 'vmap_value', 'vmap_value_aux',
        'vmap_value_and_grad', 'vmap_value_and_grad_aux', 'vmap_grad', 'vmap_hessian'))

    def __init__(self, objective, assignment, source, output, save, scoring, runtime_sha):
        self.__dict__.update(_objective=objective, _assignment=assignment, _source=source,
            _output=output, _save=save, _scoring=scoring, _next_save=0.,
            _checkpoint_seconds=0., _runtime_sha=runtime_sha, _started=False)

    def __getattr__(self, name):
        value = getattr(self._objective, name)
        if name not in self._evaluations:
            return value
        def observed(*args, **kwargs):
            result = value(*args, **kwargs)
            if self.time_elapsed >= self._next_save:
                self.flush()
            return result
        return observed

    def __setattr__(self, name, value):
        if name.startswith('_'):
            object.__setattr__(self, name, value)
        else:
            setattr(self._objective, name, value)

    @property
    def budget_exceeded(self):
        return self._objective.budget_exceeded or self.time_elapsed >= self._assignment['stop_seconds']

    def start_logging(self):
        if self._started or int(self.eval_count) != 0:
            raise ValueError('scored start repeated or evaluations preceded logging')
        value = self._objective.start_logging()
        self._started = True
        self._save(self._output / 'scored-start.json', dict(at=datetime.now(timezone.utc).isoformat(),
            entry_eval_count=0, source_sha256=self._source,
            package_sha256=self._assignment['package_sha256'], assignment=self._assignment,
            runtime_sha256=self._runtime_sha, budget_seconds=float(self.max_time)))
        return value

    def flush(self):
        started = time.monotonic()
        self._save(self._output / 'trace.json', {'trace': self._scoring.objective_trace(self._objective)})
        self._checkpoint_seconds += time.monotonic() - started
        self._next_save = float(self.time_elapsed) + 300

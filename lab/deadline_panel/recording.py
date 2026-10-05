"""Charged, public-API observation for this finite S/N/R/C/U panel."""
from datetime import datetime, timezone
import os
import time
import traceback

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_scoring import objective_trace
from lab.public_reference.screen_audit import retain


def diagnostic_failure(directory):
    save(directory / 'diagnostics-error.json', {'status': 'failed',
                                              'error': traceback.format_exc()})


class RecordedObjective:
    """Delegate to the real Objective; persist only after admitted batch calls.

    No private Objective state, clock adjustment, background evaluation or resume.
    The existing policies only evaluate with the two batched aux methods below.
    """

    def __init__(self, objective, directory, algorithm, record, stop_seconds):
        self.__dict__.update(_objective=objective, _directory=directory,
                             _algorithm=algorithm, _record=record,
                             _next_save=0.0, _stop_seconds=stop_seconds)

    def __getattr__(self, name):
        return getattr(self._objective, name)

    def __setattr__(self, name, value):
        if name.startswith('_'):
            object.__setattr__(self, name, value)
        else:
            setattr(self._objective, name, value)

    @property
    def budget_exceeded(self):
        return self._objective.budget_exceeded or self.time_elapsed >= self._stop_seconds

    def start_logging(self):
        deadline = os.environ.get('LEARN2DESIGN_WORKER_DEADLINE')
        if deadline is not None and float(deadline) - time.time() < self._stop_seconds + 30:
            raise RuntimeError('warmup left insufficient allocation time for the requested horizon')
        value = self._objective.start_logging()
        save(self._directory / 'scored-start.json', {
            'at': datetime.now(timezone.utc).isoformat(),
            'entry_eval_count': int(self.eval_count),
            'nominal_seconds': float(self.max_time), 'stop_seconds': self._stop_seconds,
        })
        return value

    def flush(self):
        started = time.monotonic()
        save(self._directory / 'partial-trace.json', {
            'trace': objective_trace(self._objective), 'partial': True,
            'eval_count': int(self.eval_count), 'scored_seconds': float(self.time_elapsed),
        })
        try:
            self._record['phase_log'] = self._algorithm.phase_log
            refinement = getattr(self._algorithm, 'refinement_evidence', None)
            if refinement is not None and 'refinement' not in self._record:
                details = dict(refinement)
                arrays = {key: details.pop(key) for key in ('best_x', 'best_merit')}
                details['retained'] = retain(self._directory / 'refinement.npz', arrays)
                self._record['refinement'] = details
            self._record['checkpoint_seconds'] += time.monotonic() - started
            save(self._directory / 'mechanism.json', self._record)
        except Exception:
            diagnostic_failure(self._directory)
        self._next_save = float(self.time_elapsed) + 300.0

    def _observed(self, function, *args, **kwargs):
        result = function(*args, **kwargs)
        refinement_ready = (hasattr(self._algorithm, 'refinement_evidence')
                            and 'refinement' not in self._record)
        if self.time_elapsed >= self._next_save or refinement_ready:
            self.flush()
        return result

    def vmap_value_aux(self, *args, **kwargs):
        return self._observed(self._objective.vmap_value_aux, *args, **kwargs)

    def vmap_value_and_grad_aux(self, *args, **kwargs):
        return self._observed(self._objective.vmap_value_and_grad_aux, *args, **kwargs)

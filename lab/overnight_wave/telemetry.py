"""Bounded paired state capture; observes existing calls without evaluating physics."""
import time
import numpy as np
from lab.public_reference.screen_audit import retain
from lab.second_wave.portfolio_audit import Audit as PortfolioAudit
from lab.second_wave.refine_audit import load_record


class Audit(PortfolioAudit):
    def __init__(self, directory, row):
        super().__init__(directory, row)
        self.last = self.incumbent = None
        self.best_loss = np.inf
        self.closed = False
        self.telemetry = row['telemetry'] = dict(version=1, cadence=50, finished=False,
            evaluated_waves=0, empty_returns=0, improvements=[], capture_seconds=0., finish_seconds=0.,
            incumbent_scope='complete continuation gradient waves logged by 14400 seconds',
            state_semantics='evaluated coordinates and matching moments before their update',
            simulator_evaluations_added=0)

    def state(self, kind, step, obj, X, m, v, age, best_x, best_merit, **extra):
        if self.closed:
            raise ValueError('telemetry already finished')
        super().state(kind, step, obj, X, m, v, age, best_x, best_merit,
                      event_count=len(self.record['events']), **extra)

    def evaluated(self, step, obj, X, m, v, age, best_x, best_merit,
                  losses, grad, feasible, penalty):
        if self.closed:
            raise ValueError('telemetry already finished')
        started = time.perf_counter()
        before, after = self.evaluation_counts
        if not 0 <= after-before <= 16:
            raise ValueError('invalid evaluated wave count')
        if after == before:
            self.telemetry['empty_returns'] += 1
            self.telemetry['capture_seconds'] += time.perf_counter()-started
            return
        if self.last is not None and (step <= int(self.last['step']) or
                before < int(self.last['eval_count_after'])):
            raise ValueError('evaluated wave order differs')
        complete = after-before == 16
        logged = float(obj.time_steps[-1])
        extra = dict(loss=losses, grad=grad, feasible=feasible, penalty=penalty,
                     eval_count_before=before, eval_count_after=after, logged_seconds=logged)
        # Copies are required: best_x and NumPy state buffers may mutate in place.
        self.last = {k: np.asarray(value).copy() for k, value in dict(x=X, m=m, v=v,
            age=age, best_x=best_x, best_merit=best_merit, lineage=self.ids,
            best_lineage=self.best_ids, population=self.population, step=step,
            seconds=float(obj.time_elapsed), event_count=len(self.record['events']),
            complete=complete, **extra).items()}
        if step <= 2 or step % 50 in (0, 1) or self.pending:
            kind = 'evaluated-before-update' if complete else 'incomplete-return-before-update'
            self.state(kind, step, obj, X, m, v, age, best_x, best_merit, **extra)
        self.pending = False
        self.telemetry['evaluated_waves'] += 1
        eligible = np.asarray(feasible, bool) & np.isfinite(losses)
        if complete and logged <= 14400 and eligible.any():
            slot = int(np.argmin(np.where(eligible, losses, np.inf)))
            value = float(np.asarray(losses)[slot])
            if value < self.best_loss:
                self.best_loss = value
                self.incumbent = {k: v.copy() for k, v in self.last.items()}
                self.incumbent['incumbent_slot'] = np.asarray(slot)
                self.telemetry['improvements'].append(dict(step=int(step), slot=slot,
                    loss=value, lineage=int(self.ids[slot]), logged_seconds=logged))
        merit = np.where(np.asarray(feasible), np.asarray(losses), 1e3+np.asarray(penalty))
        better = np.isfinite(merit) & (merit < best_merit)
        self.best_ids[better] = self.ids[better]
        self.telemetry['capture_seconds'] += time.perf_counter()-started

    def finish(self):
        """Flush bounded in-memory tail, including when an optimization fails."""
        if self.closed:
            return
        started = time.perf_counter()
        for name, arrays in (('last_evaluated', self.last), ('incumbent', self.incumbent)):
            if arrays is not None:
                self.telemetry[name] = retain(self.directory/f'telemetry-{name}.npz', arrays)
        self.telemetry['finish_seconds'] = time.perf_counter()-started
        self.telemetry['finished'] = self.closed = True


def install(algorithm, directory, row):
    """Replace an unused portfolio observer; the optimizer source stays unchanged."""
    previous = algorithm.inner._portfolio
    if (not isinstance(previous, PortfolioAudit) or isinstance(previous, Audit) or
            previous.record['events'] or previous.record['states'] or
            previous.evaluation_counts is not None or 'telemetry' in row):
        raise ValueError('telemetry must be installed once before optimization')
    audit = Audit(directory, row)
    algorithm.inner._portfolio = audit
    return audit


def verify(row, directory):
    """Verify exact bytes and cadence; method validators check scientific decisions."""
    telemetry, audit = row['telemetry'], row['portfolio_audit']
    if (telemetry['version'] != 1 or telemetry['cadence'] != 50 or
            not telemetry['finished'] or telemetry['simulator_evaluations_added'] != 0 or
            telemetry['evaluated_waves'] < 1):
        raise ValueError('incomplete telemetry')
    last = load_record(directory, telemetry['last_evaluated'])
    states = [load_record(directory, record) for record in audit['states']]
    observed = {}
    for record, state in zip(audit['states'], states, strict=True):
        if state['x'].shape != state['m'].shape or state['x'].shape != state['v'].shape:
            raise ValueError('state shape differs')
        if not 0 <= int(state['event_count']) <= len(audit['events']):
            raise ValueError('decision index differs')
        expected = np.arange(16)
        for event in audit['events'][:int(state['event_count'])]:
            expected[event['slot']] = event['lineage']
        if not np.array_equal(state['lineage'], expected):
            raise ValueError('state decision lineage differs')
        if record['kind'] in ('evaluated-before-update', 'incomplete-return-before-update'):
            step = int(state['step'])
            if step in observed or state['grad'].shape != state['x'].shape:
                raise ValueError('evaluated state differs')
            observed[step] = state
    final_step = int(last['step'])
    required = {s for s in range(1, final_step+1) if s <= 2 or s % 50 in (0, 1)}
    if not required <= observed.keys():
        raise ValueError('paired state cadence missing')
    for step in required:
        if step+1 in required and step+1 in observed:
            if int(observed[step]['eval_count_after']) != int(observed[step+1]['eval_count_before']):
                raise ValueError('paired evaluations are not consecutive')
    improvements = telemetry['improvements']
    if improvements:
        values = [event['loss'] for event in improvements]
        if any(not np.isfinite(v) for v in values) or any(b >= a for a, b in zip(values, values[1:])):
            raise ValueError('incumbent loss order differs')
        best = load_record(directory, telemetry['incumbent'])
        slot, event = int(best['incumbent_slot']), improvements[-1]
        if (not bool(best['complete']) or not bool(best['feasible'][slot]) or
                float(best['logged_seconds']) > 14400 or
                event != dict(step=int(best['step']), slot=slot, loss=float(best['loss'][slot]),
                    lineage=int(best['lineage'][slot]), logged_seconds=float(best['logged_seconds']))):
            raise ValueError('incumbent identity differs')
    elif 'incumbent' in telemetry:
        raise ValueError('incumbent has no improvement event')
    return dict(passed=True, sparse_states=len(states), improvements=len(improvements),
                last_step=final_step, complete_last_wave=bool(last['complete']))

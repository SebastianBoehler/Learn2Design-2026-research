"""Three bounded-work targets; accepted sparse proposals continue in native slots."""
from pathlib import Path
import traceback

import numpy as np

from . import geometry, records
from .model import Budget, Model, ProbeBudgetExhausted


class Policy:
    def __init__(self, directory, source, qualification=False):
        self.directory, self.source = Path(directory), source
        self.qualification = qualification
        self.thresholds = (30., 60., 90.) if qualification else (7200., 10800., 12960.)
        self.events, self.skipped, self.next_event = [], [], 0
        self.spent, self.radius = 0., geometry.INITIAL_RADIUS
        self.model = None
        self.pending = None
        self.models = self.trials = self.accepted = 0
        self.next_updates = []

    def bind(self, obj):
        bounds = np.asarray(obj.bounds, dtype=float)
        if bounds.shape != (2, int(obj.n_params)) or not np.isfinite(bounds).all() or np.any(bounds[1] <= bounds[0]):
            raise ValueError('SG invalid public bounds')
        thresholds = obj.power_thresholds
        if thresholds is None or any(g not in thresholds or not np.isfinite(thresholds[g]) or thresholds[g] <= 0
                                     for g in ('hard', 'soft', 'detector')):
            raise ValueError('SG requires finite positive public power thresholds')
        self.properties = geometry.names(obj.optimization_pairs)
        self.model = Model(obj, bounds, thresholds)

    def boundary(self, obj, algorithm, X, m, v, best_x, best_merit, selected, key, step, chunk_size):
        if self.next_event == len(self.thresholds) or obj.time_elapsed < self.thresholds[self.next_event]:
            return X, m, v
        if self.spent >= 180:
            self.skipped.extend(dict(threshold=t, reason='total_probe_target_exhausted')
                                for t in self.thresholds[self.next_event:])
            self.next_event = len(self.thresholds)
            return X, m, v
        if algorithm.correction_age.corrected is not False:
            raise ValueError('SG requires the inherited N global scalar correction')
        if not self.directory.exists():
            self.directory.mkdir(parents=True, exist_ok=False)
        number = self.next_event
        threshold = self.thresholds[number]
        self.next_event += 1
        budget = Budget(obj, self.spent)
        record = dict(event=number, threshold=threshold, started=budget.started, source=self.source,
                      qualification=self.qualification, radius_before=self.radius, steps=[], status='running')
        arrays, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
        arrays = {'before_'+k:v for k,v in arrays.items()}
        record['controller_before'] = controller
        child = None
        slot = None
        try:
            if self.model is None:
                budget.call('bind_public_model', lambda:self.bind(obj))
            self.model.calls, self.model.arrays = [], {}
            parents = self.model.current(X, chunk_size, budget)
            eligible = [p for p in parents if p['admitted'] and p['feasible'] and np.all(p['utilization'] <= 1)]
            if not eligible:
                record['status'] = 'no_feasible_current_parent'
            else:
                parent = min(eligible, key=lambda p:(p['sensitivity'], p['slot']))
                slot, current = parent['slot'], parent['x'].copy()
                record['parent_slot'] = slot
                record['parent_call'] = parent['call']
                for proposal in range(4):
                    u, scales = budget.call('physical_chart', lambda:geometry.chart(current))
                    gradient = self.model.sensitivity_gradient(current, u, budget)
                    indices = budget.call('coordinate_selection',
                        lambda:geometry.select(gradient, scales, self.properties))
                    derivative, base = self.model.derivative(current, u, scales, indices, budget)
                    self.models += 1
                    if not base['admitted']:
                        raise ProbeBudgetExhausted()
                    delta, lp = budget.call('linear_program', lambda:geometry.solve(u, scales, indices,
                        base['utilization'], derivative, self.radius))
                    item = dict(proposal=proposal, radius=self.radius, base_call=base['call'],
                                indices=indices.tolist(), lp=lp, accepted=False)
                    record['steps'].append(item)
                    arrays.update({f'proposal_{proposal}_{k}':np.asarray(value) for k,value in
                                   dict(u=u, scales=scales, gradient=gradient, indices=indices,
                                        derivative=derivative).items()})
                    if delta is None:
                        item['reason'] = 'no_model_proposal'
                        self.radius = max(geometry.MIN_RADIUS, self.radius*.25)
                        if self.radius == item['radius']:
                            item['termination_reason'] = 'minimum_radius_without_proposal'
                            break
                        continue
                    arrays[f'proposal_{proposal}_delta'] = delta
                    point = budget.call('trial_chart',
                        lambda:geometry.trial(current, u, scales, indices, delta))
                    sample = self.model.evaluate(point, budget)
                    self.trials += 1
                    self.archive(algorithm, best_x, best_merit, slot, sample)
                    gain = base['sensitivity']-sample['sensitivity']
                    ratio = gain/lp['predicted_gain']
                    feasible = sample['admitted'] and sample['feasible'] and np.all(sample['utilization'] <= 1)
                    accepted = bool(feasible and gain > 1e-10 and ratio >= .1)
                    item.update(trial_call=sample['call'], actual_gain=float(gain), ratio=float(ratio),
                                actual_feasible=bool(feasible), accepted=accepted)
                    self.radius = geometry.next_radius(self.radius, feasible, ratio)
                    item['next_radius'] = self.radius
                    if accepted:
                        current, child = point.copy(), sample
                        self.accepted += 1
                    elif self.radius == item['radius']:
                        item['termination_reason'] = 'minimum_radius_rejection'
                        break
                record['status'] = 'completed'
        except ProbeBudgetExhausted:
            record['status'] = 'probe_target_or_objective_exhausted'
        except BaseException:
            record['status'], record['error'] = 'failed', traceback.format_exc()
            raise
        finally:
            if child is not None:
                import jax.numpy as jnp
                previous = np.asarray(X).copy()
                X = jnp.asarray(X).at[slot].set(child['x'])
                m = jnp.asarray(m).at[slot].set(0.)
                v = jnp.asarray(v).at[slot].set(0.)
                self.pending = dict(slot=slot, point=child['x'].copy(), event=number,
                                    global_step=step, inserted_seconds=float(obj.time_elapsed))
                record['insertion'] = dict(slot=slot, ancestor_call=record['parent_call'],
                    child_call=child['call'], moments='zero', correction='inherited_global_scalar',
                    sibling_points_identical=bool(np.array_equal(previous[np.arange(len(X)) != slot],
                                                                np.asarray(X)[np.arange(len(X)) != slot])))
            if self.model is not None:
                for call in self.model.calls:
                    if call['admitted'] and call['feasible']:
                        algorithm.best_feasible_loss_algo = min(algorithm.best_feasible_loss_algo, call['loss'])
                        if slot is not None and call.get('slot', slot) == slot:
                            self.archive(algorithm, best_x, best_merit, slot,
                                dict(call, x=self.model.arrays[f'call_{call["call"]}_x']))
                arrays.update(self.model.arrays)
                record['calls'] = self.model.calls
            after, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
            arrays.update({'after_'+k:v for k,v in after.items()})
            record.update(controller_after=controller, operations=budget.operations,
                          radius_after=self.radius, finished_before_persistence=float(obj.time_elapsed))
            evidence = records.persist(self.directory, number, arrays, record)
            finished = float(obj.time_elapsed)
            self.spent += finished-budget.started
            self.events.append(dict(event=number, threshold=threshold, status=record['status'],
                started=budget.started, synchronized_finished=finished, actual_seconds=finished-budget.started,
                total_probe_seconds=self.spent, event_overrun_seconds=max(0., finished-budget.started-60),
                total_overrun_seconds=max(0., self.spent-180), evidence=evidence,
                inserted=child is not None, proposals=len(record['steps'])))
        return X, m, v

    @staticmethod
    def archive(algorithm, best_x, best_merit, slot, sample):
        if sample['admitted'] and sample['feasible']:
            algorithm.best_feasible_loss_algo = min(algorithm.best_feasible_loss_algo, sample['loss'])
            if sample['loss'] < best_merit[slot]:
                best_merit[slot], best_x[slot] = sample['loss'], sample['x']

    def next_update(self, obj, algorithm, X, m, v, gradient, update, step, correction, key, selected, best_x, best_merit):
        if self.pending is None:
            return
        started = float(obj.time_elapsed)
        pending, self.pending = self.pending, None
        slot = pending['slot']
        g, moment, variance = map(np.asarray, (gradient[slot], m[slot], v[slot]))
        if (np.ndim(correction) != 0 or int(correction) != step or step != pending['global_step']+1
                or not np.allclose(moment, (1-algorithm.b1)*g, rtol=1e-12, atol=1e-14)
                or not np.allclose(variance, (1-algorithm.b2)*g*g, rtol=1e-12, atol=1e-14)
                or not np.allclose(np.asarray(X[slot]), pending['point']-np.asarray(update[slot]), rtol=1e-12, atol=1e-14)):
            raise ValueError('SG continuing child next-update state differs')
        arrays, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
        arrays.update(clipped_gradient=np.asarray(gradient), native_update=np.asarray(update))
        path = self.directory/f'next-update-{pending["event"]:02d}.npz'
        records.atomic(path, lambda f:np.savez_compressed(f, **arrays))
        records.json_file(path.with_suffix('.json'), dict(pending, step=step, correction=int(correction),
            seconds=float(obj.time_elapsed), controller=controller, source=self.source,
            next_update_verified=True, arrays=dict(file=path.name, sha256=records.sha(path))))
        finished = float(obj.time_elapsed)
        self.spent += finished-started
        self.next_updates.append(dict(event=pending['event'], started=started,
            synchronized_finished=finished, actual_seconds=finished-started,
            total_probe_seconds=self.spent, next_update_verified=True))

    def report(self):
        return dict(method='SG', qualification=self.qualification, mechanism_executed=self.models>0 and self.trials>0,
            effective_thresholds=list(self.thresholds), events_attempted=len(self.events), accepted=self.accepted,
            actual_models=self.models, actual_trials=self.trials, actual_probe_seconds=self.spent,
            events=self.events, skipped_probes=self.skipped, pending_next_update=self.pending is not None,
            next_updates=self.next_updates,
            evidence_directory=str(self.directory), source=self.source,
            files={} if not self.directory.exists() else {p.name:records.sha(p) for p in sorted(self.directory.iterdir()) if p.is_file()})

    def finalize(self, obj):
        del obj
        if self.directory.exists():
            records.json_file(self.directory/'summary.json', self.report())

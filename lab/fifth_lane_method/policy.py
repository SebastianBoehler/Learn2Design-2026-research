"""Charged archive rescue; preserve incumbent and verify inserted continuations."""
from pathlib import Path
import hashlib
import traceback

import numpy as np

from lab.final_round_sg import records
from lab.final_round_sg.model import Budget as ParentBudget, ProbeBudgetExhausted, GROUPS
from .proposals import propose, insertions


class Budget(ParentBudget):
    def remaining(self):
        elapsed = float(self.obj.time_elapsed) - self.started
        return min(60-elapsed, 240-self.prior-elapsed)


class Evaluator:
    def __init__(self, obj):
        self.obj = obj
        thresholds = obj.power_thresholds
        if thresholds is None or any(g not in thresholds or not np.isfinite(thresholds[g])
                                     or thresholds[g] <= 0 for g in GROUPS):
            raise ValueError('F5 requires positive finite public power thresholds')
        self.thresholds = thresholds
        self.calls, self.arrays = [], {}

    def evaluate(self, points, chunk_size, budget, kind):
        samples = []
        for start in range(0, len(points), chunk_size):
            batch = np.asarray(points[start:start+chunk_size])
            before = len(self.obj.time_steps)
            loss, aux = budget.call(kind, lambda:self.obj.vmap_value_aux(batch))
            admitted = len(self.obj.time_steps) > before
            seconds = float(self.obj.time_steps[-1]) if admitted else None
            for offset, x in enumerate(batch):
                powers = {g:np.asarray(aux['power_values'][g][offset]).copy() for g in GROUPS}
                utilization = np.concatenate([powers[g].reshape(-1)/self.thresholds[g] for g in GROUPS])
                value = float(loss[offset])
                sensitivity = float(aux['sensitivity_loss'][offset])
                feasible = bool(aux['is_feasible'][offset])
                if (not np.isfinite(value) or not np.isfinite(sensitivity)
                        or not np.isfinite(utilization).all() or not np.isfinite(x).all()):
                    raise ValueError('F5 nonfinite true Objective response')
                number = len(self.calls)
                record = dict(call=number, kind=kind, index=start+offset, admitted=admitted,
                              seconds=seconds, loss=value, sensitivity=sensitivity, feasible=feasible)
                self.calls.append(record)
                self.arrays.update({f'call_{number}_x':x.copy(),
                                    f'call_{number}_utilization':utilization.copy(),
                                    f'call_{number}_loss':np.asarray(value),
                                    f'call_{number}_sensitivity':np.asarray(sensitivity),
                                    f'call_{number}_feasible':np.asarray(feasible),
                                    **{f'call_{number}_power_{g}':powers[g] for g in GROUPS}})
                samples.append(dict(record, x=x.copy(), utilization=utilization))
        return samples


class Policy:
    def __init__(self, directory, source, qualification=False):
        self.directory, self.source = Path(directory), source
        self.qualification = qualification
        self.thresholds = (30., 60., 90., 120.) if qualification else (1800., 5400., 9000., 12600.)
        self.next_event = 0
        self.spent = 0.
        self.events, self.skipped, self.next_updates = [], [], []
        self.pending = None
        self.trials = self.accepted = self.archives = 0
        self.models = 0

    def boundary(self, obj, algorithm, X, m, v, best_x, best_merit, selected, key, step, chunk_size):
        if self.next_event == len(self.thresholds) or obj.time_elapsed < self.thresholds[self.next_event]:
            return X, m, v
        if self.spent >= 240:
            self.skipped.extend(dict(threshold=t, reason='total_probe_target_exhausted')
                                for t in self.thresholds[self.next_event:])
            self.next_event = len(self.thresholds)
            return X, m, v
        if algorithm.correction_age.corrected is not True:
            raise ValueError('F5 requires slot-local Adam correction ages')
        self.directory.mkdir(parents=True, exist_ok=True)
        event, threshold = self.next_event, self.thresholds[self.next_event]
        self.next_event += 1
        budget = Budget(obj, self.spent)
        evaluator = Evaluator(obj)
        before, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
        arrays = {'before_'+k:v for k,v in before.items()}
        record = dict(event=event, threshold=threshold, started=budget.started, source=self.source,
                      qualification=self.qualification, controller_before=controller, status='running',
                      insertions=[], descriptors=[])
        accepted = []
        try:
            archive = evaluator.evaluate(best_x, chunk_size, budget, 'archive_reevaluation')
            eligible = [s for s in archive if s['admitted'] and s['feasible']
                        and np.all(s['utilization'] <= 1)]
            if not eligible:
                record['status'] = 'no_feasible_archive'
            else:
                parent = min(eligible, key=lambda s:(s['loss'], s['index']))
                record['parent_call'], record['parent_slot'] = parent['call'], parent['index']
                points, descriptors = propose(parent['x'], obj.optimization_pairs, event)
                record['descriptors'] = descriptors
                arrays['candidate_points'] = points
                candidates = evaluator.evaluate(points, chunk_size, budget, 'direct_physical_trial')
                incumbent = int(np.argmin(best_merit))
                accepted = insertions(candidates, best_merit, incumbent, parent['index'])
                record['incumbent_slot'] = incumbent
                record['status'] = 'completed'
        except ProbeBudgetExhausted:
            record['status'] = 'probe_target_or_objective_exhausted'
        except BaseException:
            record['status'], record['error'] = 'failed', traceback.format_exc()
            raise
        finally:
            import jax.numpy as jnp
            slots = [slot for slot, _ in accepted]
            previous = np.asarray(X).copy()
            for slot, sample in accepted:
                X = jnp.asarray(X).at[slot].set(sample['x'])
                m = jnp.asarray(m).at[slot].set(0.)
                v = jnp.asarray(v).at[slot].set(0.)
                record['insertions'].append(dict(slot=slot, child_call=sample['call'],
                    replaced_archive_loss=float(best_merit[slot]), child_loss=sample['loss'],
                    parent_gain=parent['loss']-sample['loss'], moments='zero', correction='slot_local'))
                descriptor = record['descriptors'][sample['index']]
                record['insertions'][-1].update(proposal_kind=descriptor['kind'],
                    coordinate=descriptor['coordinate'],
                    new_parent_improvement=bool(sample['loss'] < parent['loss']-1e-10),
                    point_sha256=hashlib.sha256(sample['x'].tobytes()).hexdigest())
                best_merit[slot], best_x[slot] = sample['loss'], sample['x']
            if slots:
                algorithm.correction_age.clear('F5_insertion', slots, step, obj.budget_progress_fraction)
                self.accepted += len(slots)
                self.pending = dict(event=event, global_step=step, slots=slots,
                                    points=np.asarray([s['x'] for _, s in accepted]),
                                    inserted_seconds=float(obj.time_elapsed))
            record['sibling_points_identical'] = bool(np.array_equal(
                previous[np.isin(np.arange(len(X)), slots, invert=True)],
                np.asarray(X)[np.isin(np.arange(len(X)), slots, invert=True)]))
            for call in evaluator.calls:
                if call['admitted'] and call['feasible']:
                    algorithm.best_feasible_loss_algo = min(algorithm.best_feasible_loss_algo, call['loss'])
            self.trials += sum(c['kind'] == 'direct_physical_trial' for c in evaluator.calls)
            self.archives += sum(c['kind'] == 'archive_reevaluation' for c in evaluator.calls)
            arrays.update(evaluator.arrays)
            after, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
            untouched = np.isin(np.arange(len(X)), slots, invert=True)
            violations = []
            for name in ('X', 'm', 'v', 'best_x', 'best_merit', 'ages'):
                if not np.array_equal(before[name][untouched], after[name][untouched], equal_nan=True):
                    violations.append('unaffected '+name)
            for name in ('rng_key', 'selected', 'step'):
                if not np.array_equal(before[name], after[name]):
                    violations.append(name)
            record['untouched_native_state_verified'] = not violations
            if violations:
                record.update(status='failed', error='F5 changed native state: '+', '.join(violations))
            arrays.update({'after_'+k:v for k,v in after.items()})
            record.update(controller_after=controller, calls=evaluator.calls, operations=budget.operations,
                          finished_before_persistence=float(obj.time_elapsed))
            evidence = records.persist(self.directory, event, arrays, record)
            finished = float(obj.time_elapsed)
            self.spent += finished-budget.started
            self.events.append(dict(event=event, threshold=threshold, status=record['status'],
                started=budget.started, synchronized_finished=finished, actual_seconds=finished-budget.started,
                total_probe_seconds=self.spent, event_overrun_seconds=max(0., finished-budget.started-60),
                total_overrun_seconds=max(0., self.spent-240), evidence=evidence, inserted=bool(slots),
                inserted_slots=slots))
            if violations:
                raise ValueError(record['error'])
        return X, m, v

    def next_update(self, obj, algorithm, X, m, v, gradient, update, step, correction,
                    key, selected, best_x, best_merit):
        if self.pending is None:
            return
        started = float(obj.time_elapsed)
        pending = self.pending
        slots = pending['slots']
        g = np.asarray(gradient)[slots]
        if (step != pending['global_step']+1 or np.asarray(correction).shape != (len(X), 1)
                or not np.all(np.asarray(correction)[slots] == 1)
                or not np.allclose(np.asarray(m)[slots], (1-algorithm.b1)*g, rtol=1e-12, atol=1e-14)
                or not np.allclose(np.asarray(v)[slots], (1-algorithm.b2)*g*g, rtol=1e-12, atol=1e-14)
                or not np.allclose(np.asarray(X)[slots], pending['points']-np.asarray(update)[slots],
                                   rtol=1e-12, atol=1e-14)):
            raise ValueError('F5 inserted child first native update differs')
        arrays, controller = records.snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step)
        arrays.update(clipped_gradient=np.asarray(gradient), native_update=np.asarray(update))
        path = self.directory/f'next-update-{pending["event"]:02d}.npz'
        records.atomic(path, lambda f:np.savez_compressed(f, **arrays))
        records.json_file(path.with_suffix('.json'), dict(pending, step=step,
            correction=np.asarray(correction), seconds=float(obj.time_elapsed), controller=controller,
            source=self.source, next_update_verified=True, arrays=dict(file=path.name, sha256=records.sha(path))))
        finished = float(obj.time_elapsed)
        self.spent += finished-started
        self.next_updates.append(dict(event=pending['event'], next_update_verified=True,
            started=started, synchronized_finished=finished, actual_seconds=finished-started,
            total_probe_seconds=self.spent))
        self.pending = None

    def report(self):
        return dict(method='F5', qualification=self.qualification,
            mechanism_executed=self.trials > 0 and self.accepted > 0 and bool(self.next_updates),
            effective_thresholds=list(self.thresholds), events_attempted=len(self.events), accepted=self.accepted,
            actual_models=0, actual_trials=self.trials, archive_evaluations=self.archives,
            actual_probe_seconds=self.spent, pending_next_update=self.pending is not None,
            events=self.events, skipped_probes=self.skipped, next_updates=self.next_updates,
            correction_policy='slot-local age reset on moment clear', source=self.source,
            evidence_directory=str(self.directory), files={} if not self.directory.exists() else
            {p.name:records.sha(p) for p in sorted(self.directory.iterdir()) if p.is_file()})

    def finalize(self, obj):
        del obj
        self.directory.mkdir(parents=True, exist_ok=True)
        records.json_file(self.directory/'summary.json', self.report())

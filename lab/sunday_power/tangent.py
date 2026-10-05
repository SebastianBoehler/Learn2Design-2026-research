"""Charged public-aux derivatives and actual feasibility for coupled optical trials."""
import time
import numpy as np
from scipy.special import expit, logit

from .tangent_geometry import (ACTIVE, GROUPS, RADIUS, derivative_check,
                               difference_points, direction)


class TangentOperator:
    def __init__(self, context):
        self.bounds = np.asarray(context['bounds'], float)
        self.thresholds = {g: float(context['thresholds'][g]) for g in GROUPS}
        if (self.bounds.ndim != 2 or self.bounds.shape[0] != 2 or
                not np.isfinite(self.bounds).all() or
                np.any(self.bounds[1] <= self.bounds[0]) or
                any(not np.isfinite(v) or v <= 0 for v in self.thresholds.values())):
            raise ValueError('tangent public bounds or thresholds differ')
        self.objective = None

    def _bind(self, obj):
        import jax
        import jax.numpy as jnp
        if not obj.unbounded:
            raise ValueError('tangent parent and logging require Objective logit space')
        raw = obj.value_function_aux(unbounded=False)
        if raw is None:
            raise RuntimeError('tangent requires public value_function_aux')
        lower = jnp.asarray(self.bounds[0])
        scale = jnp.asarray(self.bounds[1]-self.bounds[0])

        def mapped(unit):
            return raw(lower+scale*unit)

        def selected(unit, active):
            loss, aux = mapped(unit)
            ratios = jnp.concatenate([jnp.ravel(aux['power_values'][g]) /
                                      self.thresholds[g] for g in GROUPS])
            response = jnp.concatenate((jnp.reshape(aux['sensitivity_loss'], (1,)),
                                        ratios[active]))
            return response, (loss, aux)

        self.evaluate = jax.jit(mapped)
        self.derivatives = jax.jit(jax.jacrev(selected, argnums=0, has_aux=True))
        self.objective = obj

    def _ratios(self, aux):
        return np.concatenate([np.asarray(aux['power_values'][g], float).reshape(-1) /
                               self.thresholds[g] for g in GROUPS])

    def stage(self, obj, parent, remaining_seconds):
        """Return child, retained arrays and mechanics record; outer policy owns total cap."""
        import jax
        import jax.numpy as jnp
        started = float(obj.time_elapsed)
        allowed = min(120., float(remaining_seconds))
        record = dict(reason='cap_exhausted', accepted=False, ready=False,
                      derivative_sanity=False, finite_trial=False, compile_seconds=0.,
                      active_count=ACTIVE, radius=RADIUS, calls=[], started=started)
        arrays = dict(parent_x=np.asarray(parent['x'], float).copy(),
                      parent_loss=np.asarray(parent['loss'], float))
        child = None

        def opened():
            return not obj.budget_exceeded and float(obj.time_elapsed)-started < allowed

        def retain_call(unit, result, kind, before):
            loss, aux = jax.device_get(result)
            loss = float(loss)
            x = logit(np.asarray(unit, float))
            count, entries = int(obj.eval_count), len(obj.time_steps)
            obj.log_evaluation(params=x, loss=loss, aux=aux)
            admitted = len(obj.time_steps) == entries+1
            if admitted and int(obj.eval_count) != count+1:
                raise ValueError('tangent Objective accounting differs')
            seconds = float(obj.time_steps[-1]) if admitted else None
            ratios = self._ratios(aux)
            finite = (np.isfinite(x).all() and np.isfinite(loss) and
                      np.isfinite(float(aux['sensitivity_loss'])) and
                      np.isfinite(ratios).all() and np.all(ratios >= 0))
            sample = dict(x=x, loss=loss, aux=aux, ratios=ratios,
                          admitted=admitted, seconds=seconds, finite=bool(finite))
            number = len(record['calls'])
            arrays.update({f'call_{number}_x': x, f'call_{number}_loss': np.asarray(loss),
                           f'call_{number}_utilization': ratios,
                           f'call_{number}_sensitivity': np.asarray(aux['sensitivity_loss']),
                           f'call_{number}_feasible': np.asarray(aux['is_feasible'])})
            record['calls'].append(dict(kind=kind, started=before,
                finished=float(obj.time_elapsed), admitted=admitted, seconds=seconds,
                finite=bool(finite), feasible=bool(aux['is_feasible'])))
            return sample

        def evaluate(unit, kind):
            before = float(obj.time_elapsed)
            return retain_call(unit, self.evaluate(jnp.asarray(unit)), kind, before)

        try:
            if not opened():
                return child, arrays, record
            if self.objective is None:
                self._bind(obj)
            elif self.objective is not obj:
                raise ValueError('tangent callable cannot be reused across Objectives')
            original_unit = expit(arrays['parent_x'])
            if not np.isfinite(arrays['parent_x']).all():
                record['reason'] = 'nonfinite_parent'
                return child, arrays, record
            unit = np.clip(original_unit, 1e-12, 1-1e-12)
            record['interior_clipped_coordinates'] = int(np.count_nonzero(unit != original_unit))
            base = evaluate(unit, 'base')
            if not base['finite'] or not base['admitted'] or not bool(base['aux']['is_feasible']):
                record['reason'] = 'invalid_parent'
                return child, arrays, record
            if not len(base['ratios']) or np.max(base['ratios']) < .9:
                record['reason'] = 'inactive_power_limits'
                return child, arrays, record
            active = np.argsort(-base['ratios'], kind='stable')[:ACTIVE]
            active = np.pad(active, (0, ACTIVE-len(active)), mode='edge')
            arrays['active'] = active
            if not opened():
                return child, arrays, record
            before = float(obj.time_elapsed)
            tick = time.perf_counter()
            executable = self.derivatives.lower(jnp.asarray(unit), jnp.asarray(active)).compile()
            record['compile_seconds'] = time.perf_counter()-tick
            if not opened():
                return child, arrays, record
            derivative, result = executable(jnp.asarray(unit), jnp.asarray(active))
            derivative = np.asarray(derivative, float)
            model = retain_call(unit, result, 'derivative', before)
            arrays['derivative'] = derivative
            if not model['finite'] or not model['admitted'] or not np.isfinite(derivative).all():
                record['reason'] = 'nonfinite_derivative'
                return child, arrays, record
            delta, record['reason'] = direction(unit, model['ratios'][active], derivative)
            if delta is None:
                return child, arrays, record
            arrays['delta'] = delta
            points = difference_points(unit, delta)
            observed = []
            for point in points:
                if not opened():
                    record['reason'] = 'cap_exhausted'
                    return child, arrays, record
                sample = evaluate(point, 'finite_difference')
                if not sample['finite'] or not sample['admitted']:
                    record['reason'] = 'invalid_finite_difference'
                    return child, arrays, record
                observed.append(np.r_[sample['aux']['sensitivity_loss'], sample['ratios'][active]])
            good, actual, predicted = derivative_check(points, observed, derivative)
            arrays.update(difference_points=points, difference_actual=actual,
                          difference_predicted=predicted)
            record['derivative_sanity'] = good
            if not good:
                record['reason'] = 'derivative_sanity_failed'
                return child, arrays, record
            for factor in (1., .5, .25, .125):
                if not opened():
                    record['reason'] = 'cap_exhausted'
                    break
                trial = evaluate(unit+factor*delta, 'trial')
                arrays['predicted_utilization'] = model['ratios'][active]+derivative[1:]@(factor*delta)
                record['predicted_gain'] = float(-derivative[0]@(factor*delta))
                record['finite_trial'] |= trial['finite'] and trial['admitted']
                if (opened() and trial['finite'] and trial['admitted'] and
                        bool(trial['aux']['is_feasible']) and np.all(trial['ratios'] <= 1) and
                        trial['loss'] < min(base['loss'], float(parent['loss']))-1e-10):
                    child = dict(x=trial['x'], loss=trial['loss'], feasible=True,
                                 seconds=trial['seconds'])
                    record.update(reason='accepted', accepted=True, factor=factor,
                                  actual_gain=float(base['loss']-trial['loss']))
                    break
                record['reason'] = 'trial_rejected'
            return child, arrays, record
        finally:
            spent = float(obj.time_elapsed)-started
            record.update(finished=float(obj.time_elapsed), spent_seconds=spent,
                          cap_overrun_seconds=max(0., spent-allowed))
            record['ready'] = bool(record['derivative_sanity'] and record['finite_trial'] and
                                   spent <= allowed and record['cap_overrun_seconds'] == 0)

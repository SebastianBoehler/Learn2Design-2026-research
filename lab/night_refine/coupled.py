"""Adaptive independent optical refinement; every actual response is Objective logged."""
import time
import numpy as np
from .geometry import (ACTIVE, INITIAL_RADIUS, MAX_STEPS, derivative_check,
                       difference_points, direction, next_radius)
from lab.followup_wave.power_operator import GROUPS


class CoupledOperator:
    def __init__(self, ctx):
        self.thresholds = ctx['thresholds']
        self.objective = None

    def _bind(self, obj):
        import jax
        import jax.numpy as jnp
        if not obj.unbounded:
            raise ValueError('coupled policy requires native logit space')
        raw = obj.value_function_aux(unbounded=True)
        if raw is None:
            raise ValueError('public Objective auxiliary callable unavailable')

        def selected(x, active):
            loss, aux = raw(x)
            powers = jnp.concatenate([jnp.ravel(aux['power_values'][g]) /
                                      self.thresholds[g] for g in GROUPS])
            return jnp.r_[aux['sensitivity_loss'], powers[active]], (loss, aux)

        self.evaluate = jax.jit(raw)
        self.derivatives = jax.jit(jax.jacrev(selected, argnums=0, has_aux=True))
        self.objective = obj

    def _ratios(self, aux):
        return np.concatenate([np.asarray(aux['power_values'][g]).reshape(-1) /
                               self.thresholds[g] for g in GROUPS])

    def stage(self, obj, parent, remaining_seconds):
        import jax
        import jax.numpy as jnp
        started = float(obj.time_elapsed)
        record = dict(inner_started=started, accepted=False, ready=False, calls=[], steps=[],
                      compile_seconds=0., reason='cap_exhausted')
        arrays = dict(parent_x=np.asarray(parent['x']).copy(), parent_loss=np.asarray(parent['loss']))
        child = None

        def opened():
            return not obj.budget_exceeded and float(obj.time_elapsed)-started < remaining_seconds

        def logged(x, result, kind, before):
            loss, aux = jax.device_get(result)
            x, loss = np.asarray(x, float), float(loss)
            count, entries = int(obj.eval_count), len(obj.time_steps)
            obj.log_evaluation(params=x, loss=loss, aux=aux)
            admitted = len(obj.time_steps) == entries+1
            if admitted and int(obj.eval_count) != count+1:
                raise ValueError('coupled Objective accounting differs')
            seconds = float(obj.time_steps[-1]) if admitted else None
            utility = self._ratios(aux)
            finite = bool(np.isfinite(x).all() and np.isfinite(loss) and
                np.isfinite(aux['sensitivity_loss']) and np.isfinite(utility).all()
                and np.all(utility >= 0))
            number = len(record['calls'])
            arrays.update({f'call_{number}_{k}': np.asarray(v) for k, v in
                dict(x=x, loss=loss, utilization=utility, sensitivity=aux['sensitivity_loss'],
                     feasible=aux['is_feasible']).items()})
            record['calls'].append(dict(kind=kind, started=before, finished=float(obj.time_elapsed),
                admitted=admitted, seconds=seconds, finite=finite, feasible=bool(aux['is_feasible'])))
            if admitted:
                batched = jax.tree_util.tree_map(lambda a: np.asarray(a)[None], aux)
                obj._refinement.observe(obj, x[None], [loss], batched, seconds)
            return dict(x=x, loss=loss, aux=aux, utility=utility, finite=finite,
                        admitted=admitted, seconds=seconds, index=number)

        def evaluate(x, kind):
            before = float(obj.time_elapsed)
            return logged(x, self.evaluate(jnp.asarray(x)), kind, before)

        try:
            if not opened():
                return child, arrays, record
            if self.objective is None:
                self._bind(obj)
            elif self.objective is not obj:
                raise ValueError('coupled Objective reuse')
            base = evaluate(arrays['parent_x'], 'base')
            if not (base['finite'] and base['admitted'] and bool(base['aux']['is_feasible'])
                    and np.all(base['utility'] <= 1)):
                record['reason'] = 'invalid_parent'
                return child, arrays, record
            radius = INITIAL_RADIUS
            for iteration in range(MAX_STEPS):
                if not opened():
                    break
                active = np.argsort(-base['utility'], kind='stable')[:ACTIVE]
                active = np.pad(active, (0, ACTIVE-len(active)), mode='edge')
                prefix = f'step_{iteration}_'
                step = dict(base=base['index'], radius=radius, active=active.tolist(),
                            derivative_sanity=False, trial=None, accepted=False)
                record['steps'].append(step)
                before = float(obj.time_elapsed)
                tick = time.perf_counter()
                executable = self.derivatives.lower(jnp.asarray(base['x']), jnp.asarray(active)).compile()
                record['compile_seconds'] += time.perf_counter()-tick
                if not opened():
                    break
                derivative, result = executable(jnp.asarray(base['x']), jnp.asarray(active))
                derivative = np.asarray(derivative)
                model = logged(base['x'], result, 'derivative', before)
                step['model'] = model['index']
                arrays[prefix+'derivative'] = derivative
                if not model['finite'] or not model['admitted'] or not np.isfinite(derivative).all():
                    record['reason'] = 'nonfinite_derivative'
                    break
                delta = direction(base['x'], model['utility'][active], derivative, radius)
                if delta is None:
                    record['reason'] = 'no_predicted_gain'
                    break
                points = difference_points(base['x'], delta)
                arrays.update({prefix+'delta': delta, prefix+'difference_points': points})
                observed, indices = [], []
                for point in points:
                    if not opened():
                        break
                    sample = evaluate(point, 'finite_difference')
                    if not sample['finite'] or not sample['admitted']:
                        break
                    indices.append(sample['index'])
                    observed.append(np.r_[sample['aux']['sensitivity_loss'], sample['utility'][active]])
                step['differences'] = indices
                if len(observed) != 2:
                    record['reason'] = 'incomplete_difference'
                    break
                good, actual, predicted = derivative_check(points, observed, derivative)
                step['derivative_sanity'] = good
                arrays.update({prefix+'difference_actual': actual, prefix+'difference_predicted': predicted})
                if not good:
                    record['reason'] = 'derivative_sanity_failed'
                    break
                if not opened():
                    break
                trial = evaluate(base['x']+delta, 'trial')
                step['trial'] = trial['index']
                predicted_gain = float(-derivative[0] @ delta)
                gain = float(base['aux']['sensitivity_loss']-trial['aux']['sensitivity_loss'])
                ratio = gain / predicted_gain
                feasible = bool(trial['finite'] and trial['admitted'] and
                    trial['aux']['is_feasible'] and np.all(trial['utility'] <= 1))
                step.update(predicted_gain=predicted_gain, actual_gain=gain,
                            ratio=ratio if np.isfinite(ratio) else None, actual_feasible=feasible)
                if (opened() and feasible and ratio >= .1 and
                        trial['loss'] < min(base['loss'], float(parent['loss']))-1e-10):
                    step['accepted'] = True
                    base = trial
                    child = dict(x=trial['x'], loss=trial['loss'], seconds=trial['seconds'])
                    record['accepted'] = True
                radius = next_radius(radius, feasible, ratio)
                step['next_radius'] = radius
                record['reason'] = 'accepted' if step['accepted'] else 'trial_rejected'
            return child, arrays, record
        finally:
            spent = float(obj.time_elapsed)-started
            record.update(inner_finished=float(obj.time_elapsed), inner_spent_seconds=spent,
                          cap_overrun_seconds=max(0., spent-remaining_seconds))
            record['ready'] = bool(any(s['derivative_sanity'] and s['trial'] is not None and
                record['calls'][s['trial']]['finite'] and record['calls'][s['trial']]['admitted']
                for s in record['steps']) and
                all(s['derivative_sanity'] for s in record['steps'] if s.get('differences')) and
                spent <= remaining_seconds)

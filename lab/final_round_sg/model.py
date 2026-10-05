"""Public Objective evaluations/JAX derivatives with synchronized charged time."""
import numpy as np

GROUPS = ('hard', 'soft', 'detector')


class ProbeBudgetExhausted(Exception):
    """Declared no-further-probe transition, not a numerical recovery path."""


class Budget:
    def __init__(self, obj, prior_seconds):
        self.obj, self.prior = obj, prior_seconds
        self.started = float(obj.time_elapsed)
        self.operations = []

    def remaining(self):
        elapsed = float(self.obj.time_elapsed)-self.started
        return min(60-elapsed, 180-self.prior-elapsed)

    def call(self, kind, operation):
        import jax
        if self.obj.budget_exceeded or self.remaining() <= 0:
            raise ProbeBudgetExhausted()
        before, remaining = float(self.obj.time_elapsed), self.remaining()
        record = dict(kind=kind, started=before, target_remaining_at_start=remaining)
        self.operations.append(record)
        try:
            # device_get waits for every output leaf, including model primals.
            output = jax.device_get(operation())
            record['status'] = 'completed'
            return output
        except BaseException:
            record['status'] = 'failed'
            raise
        finally:
            record['synchronized_finished'] = float(self.obj.time_elapsed)
            record['actual_seconds'] = record['synchronized_finished']-before
            record['overrun_seconds'] = max(0., record['actual_seconds']-remaining)


class Model:
    def __init__(self, obj, bounds, thresholds):
        import jax
        import jax.numpy as jnp
        raw = obj.value_function_aux(unbounded=False)
        if raw is None:
            raise ValueError('SG requires the public Objective aux callable')
        self.obj, self.thresholds = obj, thresholds
        lo, width = jnp.asarray(bounds[0]), jnp.asarray(bounds[1]-bounds[0])

        def gradient(u):
            loss, aux = raw(lo+width*u)
            return aux['sensitivity_loss'], (loss, aux)

        def response(u, scales, indices, z):
            moved = u.at[indices].add(scales[indices]*z)
            loss, aux = raw(lo+width*moved)
            powers = jnp.concatenate([jnp.ravel(aux['power_values'][g])/thresholds[g] for g in GROUPS])
            return jnp.r_[aux['sensitivity_loss'], powers], (loss, aux)

        self.raw = jax.jit(raw)
        self.gradient = jax.jit(jax.value_and_grad(gradient, has_aux=True))
        self.jacobian = jax.jit(jax.jacfwd(response, argnums=3, has_aux=True))
        self.bounds = np.asarray(bounds)
        self.calls, self.arrays = [], {}

    def retain(self, x, loss, aux, kind, *, already_logged=False, before_entries=None):
        import jax
        loss, aux = jax.device_get((loss, aux))
        count = len(self.obj.time_steps) if before_entries is None else before_entries
        if not already_logged:
            self.obj.log_evaluation(params=x, loss=loss, aux=aux)
        admitted = len(self.obj.time_steps) > count
        seconds = float(self.obj.time_steps[-1]) if admitted else None
        number = len(self.calls)
        utility = np.concatenate([np.asarray(aux['power_values'][g]).reshape(-1)/self.thresholds[g] for g in GROUPS])
        sensitivity = float(aux['sensitivity_loss'])
        record = dict(kind=kind, admitted=admitted, seconds=seconds, loss=float(loss),
                      sensitivity=sensitivity, feasible=bool(aux['is_feasible']), call=number)
        self.calls.append(record)
        from .geometry import chart
        physical = self.bounds[0]+(self.bounds[1]-self.bounds[0])*chart(x)[0]
        values = dict(x=x, physical=physical, loss=loss, sensitivity=sensitivity,
                      utilization=utility, feasible=aux['is_feasible'])
        values.update({'power_'+g:aux['power_values'][g] for g in GROUPS})
        self.arrays.update({f'call_{number}_{k}':np.asarray(v) for k,v in values.items()})
        if not all(np.isfinite(a).all() for a in (np.asarray(x), np.asarray(loss), utility, np.asarray(sensitivity))):
            raise ValueError('SG nonfinite true Objective response')
        return dict(record, x=np.asarray(x).copy(), utilization=utility)

    def current(self, X, chunk_size, budget):
        rows = []
        for start in range(0, len(X), chunk_size):
            points = np.asarray(X[start:start+chunk_size])
            entries = len(self.obj.time_steps)
            losses, aux = budget.call('parent_batch', lambda:self.obj.vmap_value_aux(points))
            admitted = len(self.obj.time_steps) > entries
            for i, loss in enumerate(losses):
                sliced = {k:({g:np.asarray(v)[i] for g,v in value.items()} if isinstance(value,dict)
                             else np.asarray(value)[i]) for k,value in aux.items()}
                row = self.retain(points[i], loss, sliced, 'parent', already_logged=True,
                                  before_entries=entries if admitted else len(self.obj.time_steps))
                row['slot'] = start+i
                self.calls[-1]['slot'] = start+i
                rows.append(row)
        return rows

    def sensitivity_gradient(self, x, u, budget):
        (sensitivity, (loss, aux)), gradient = budget.call('sensitivity_gradient', lambda:self.gradient(u))
        self.retain(x, loss, aux, 'sensitivity_gradient')
        gradient = np.asarray(gradient)
        if not np.isfinite(gradient).all():
            raise ValueError('SG nonfinite physical sensitivity gradient')
        return gradient

    def derivative(self, x, u, scales, indices, budget):
        derivative, (loss, aux) = budget.call('all_constraint_jacobian',
            lambda:self.jacobian(u, scales, indices, np.zeros(len(indices))))
        base = self.retain(x, loss, aux, 'all_constraint_jacobian')
        if not np.isfinite(derivative).all():
            raise ValueError('SG nonfinite all-constraint Jacobian')
        return np.asarray(derivative), base

    def evaluate(self, x, budget):
        from .geometry import chart
        physical = self.bounds[0]+(self.bounds[1]-self.bounds[0])*chart(x)[0]
        loss, aux = budget.call('trial', lambda:self.raw(physical))
        return self.retain(x, loss, aux, 'trial')

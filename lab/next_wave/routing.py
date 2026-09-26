"""R: fingerprinted native16 search plus feasible routing simplification/release."""
import hashlib
from types import ModuleType
import numpy as np
from .routing_state import Routing

ORIGINAL_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('R native source fingerprint differs')
    changes = [
        ('        obj.start_logging()',
         '        obj.warmup_vmap_value_aux(batch_size=8)\n        obj.start_logging()'),
        ('\n        m = jnp.zeros_like(X)\n',
         '\n        self._routing.started(obj, X)\n        m = jnp.zeros_like(X)\n'),
        ('        while not obj.budget_exceeded:\n            step += 1',
         '        while not obj.budget_exceeded:\n'
         '            X, m, v, best_x, best_merit = self._routing.before(obj, X, m, v, best_x, best_merit, step)\n'
         '            if obj.budget_exceeded:\n                break\n            step += 1'),
        ('            pen_np = np.asarray(pen_j, dtype=np.float64)',
         '            pen_np = np.asarray(pen_j, dtype=np.float64)\n'
         '            self._routing.evaluated(obj, X, m, v, step, losses_np, feas_np, pen_np)\n'
         '            if obj.budget_exceeded:\n                break'),
        ('            m = self.b1 * m + (1 - self.b1) * g\n'
         '            v = self.b2 * v + (1 - self.b2) * g * g\n'
         '            mhat = m / (1 - self.b1 ** step)\n'
         '            vhat = v / (1 - self.b2 ** step)',
         '            m, v, mhat, vhat = self._routing.memory(obj, m, v, g, step, self.b1, self.b2)'),
        ('            X = X - upd',
         '            upd = self._routing.mask_update(obj, X, m, v, upd, step)\n            X = X - upd'),
        ('                    selected.add(sf)',
         '                    selected.add(sf)\n'
         '                    self._routing.event_start(X, m, v)'),
        ('                    for elite_s, worst_s in segs:\n',
         '                    for elite_s, worst_s in segs:\n'
         '                        worst_s = self._routing.eligible(worst_s, obj.time_elapsed)\n'),
        ('                    self.phase_log.append(\n                        f"select@',
         '                    self._routing.reset("selection", replaced, step, obj.time_elapsed, all_memory=True, state=(X, m, v))\n'
         '                    self.phase_log.append(\n                        f"select@'),
        ('                    nonlocal X, m, v\n                    ws = self._ws_index',
         '                    nonlocal X, m, v\n'
         '                    kick_idx = self._routing.eligible(kick_idx, obj.time_elapsed)\n'
         '                    if not len(kick_idx):\n                        return\n'
         '                    self._routing.event_start(X, m, v)\n'
         '                    ws = self._ws_index'),
        ('                    best_merit[kick_idx] = np.inf',
         '                    self._routing.reset("kick", kick_idx, step, obj.time_elapsed, state=(X, m, v))\n'
         '                    best_merit[kick_idx] = np.inf'),
        ('            if np.any(bad):\n                Xnp = np.array(X, copy=True)',
         '            if np.any(bad):\n'
         '                if np.any(self._routing.protect[bad] > obj.time_elapsed):\n'
         '                    raise ValueError("R protected child encountered nonfinite state")\n'
         '                self._routing.reset("rescue", np.flatnonzero(bad), step, obj.time_elapsed)\n'
         '                m = jnp.where(bad[:, None], 0., m)\n'
         '                v = jnp.where(bad[:, None], 0., v)\n'
         '                Xnp = np.array(X, copy=True)'),
    ]
    for before, after in changes:
        if original.count(before) != 1:
            raise ValueError('R source anchor is not unique: '+before[:70])
        original = original.replace(before, after, 1)
    return original


class HorizonReached(Exception):
    """An admitted last partial gradient wave already exhausted the public clock."""


class Algorithm:
    def __init__(self, module, directory, row):
        self.module, self.row = module, row
        self.inner = module.ParallelAdamSubmission()
        self.used = False
        expected = dict(n_chains=16, chunk_size=8, screen_pool=1024, reparam=False,
            select_keep_moments=False, noise0=0., noise_final=0., polish_start=0.,
            es_frac=0., polyak_ema=0., penalty='default')
        if any(getattr(self.inner, key) != value for key, value in expected.items()) or self.inner._resume_from:
            raise ValueError('R native configuration differs')
        self.inner._routing = Routing(directory, row)
        self.correction_age = self.inner._routing

    @property
    def phase_log(self):
        return self.inner.phase_log

    def optimize(self, obj, init_params=None, random_seed=None, **kwargs):
        if self.used or kwargs or init_params is not None:
            raise ValueError('R forbids reuse, overrides and external starts')
        self.used = True
        r = self.inner._routing
        r.initialize(obj)
        # This wrapper emits exactly the original two gradient calls per wave;
        # the shared public-Objective observer still sees both original aux trees.
        def gradients(objective, X, chunk_size):
            import jax.numpy as jnp
            outputs, times, call_indices, auxiliary = [], [], [], []
            for i in range(0, len(X), chunk_size):
                if objective.budget_exceeded:
                    raise HorizonReached
                loss, grad, aux = objective.vmap_value_and_grad_aux(X[i:i+chunk_size])
                outputs.append((loss, grad, aux['is_feasible'], aux['penalty']))
                auxiliary.append(aux)
                times.extend([float(objective.time_steps[-1])]*len(loss))
                call_indices.extend(range(len(loss)))
            r.last_times = np.asarray(times)
            r.last_indices = np.asarray(call_indices)
            r.last_auxiliary = auxiliary
            r.last_gradients = [part[1] for part in outputs]
            return tuple(jnp.concatenate([part[i] for part in outputs]) for i in range(4))
        self.inner._chunked_vg_aux = gradients
        try:
            return self.inner.optimize(obj, random_seed=random_seed)
        except HorizonReached:
            if not obj.budget_exceeded:
                raise
        finally:
            r.finish()


def build(path, directory, row, seed):
    del seed
    text = source_text(path.read_text())
    module = ModuleType('next_wave_native_routing')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':routing', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=ORIGINAL_SHA,
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), method='R',
        initializer='native16', coordinate_lifetimes=True)
    row['algorithm_source'] = module.source_fork
    return Algorithm(module, directory, row)


def verify(row, directory, pilot=False):
    from .routing_audit import verify as validate
    return validate(row, directory, pilot)

"""Native16 search with charged, measured source-power redistribution."""
import hashlib
from types import ModuleType
import numpy as np
from .power_profiles import PowerProfiles

ORIGINAL_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('power profile native source differs')
    changes = [
        ('        obj.start_logging()',
         '        obj.warmup_vmap_value_aux(batch_size=8)\n        obj.start_logging()'),
        ('\n        m = jnp.zeros_like(X)\n',
         '\n        self._power.started(obj, X)\n        m = jnp.zeros_like(X)\n'),
        ('        while not obj.budget_exceeded:\n            step += 1',
         '        while not obj.budget_exceeded:\n'
         '            X, m, v, best_x, best_merit = self._power.before(obj, X, m, v, best_x, best_merit, step)\n'
         '            if obj.budget_exceeded:\n                break\n            step += 1'),
        ('            pen_np = np.asarray(pen_j, dtype=np.float64)',
         '            pen_np = np.asarray(pen_j, dtype=np.float64)\n'
         '            self._power.evaluated(obj, X, m, v, step, losses_np, feas_np, pen_np)'),
        ('            m = self.b1 * m + (1 - self.b1) * g\n'
         '            v = self.b2 * v + (1 - self.b2) * g * g\n'
         '            mhat = m / (1 - self.b1 ** step)\n'
         '            vhat = v / (1 - self.b2 ** step)',
         '            m, v, mhat, vhat = self._power.memory(m, v, g, step, self.b1, self.b2)'),
        ('                    self.phase_log.append(\n                        f"select@',
         '                    self._power.native_reset("selection", replaced, step, all_memory=True)\n'
         '                    self.phase_log.append(\n                        f"select@'),
        ('                    best_merit[kick_idx] = np.inf',
         '                    self._power.native_reset("kick", kick_idx, step)\n'
         '                    best_merit[kick_idx] = np.inf'),
    ]
    for before, after in changes:
        if original.count(before) != 1:
            raise ValueError('power profile source anchor differs: '+before[:60])
        original = original.replace(before, after, 1)
    return original


class HorizonReached(Exception):
    """A partial native gradient wave reached the scored horizon."""


class Algorithm:
    def __init__(self, module, directory, row):
        self.module, self.row = module, row
        self.inner = module.ParallelAdamSubmission()
        self.used = False
        expected = dict(n_chains=16, chunk_size=8, screen_pool=1024, reparam=False,
            select_keep_moments=False, noise0=0., noise_final=0., polish_start=0.,
            es_frac=0., polyak_ema=0., penalty='default')
        if any(getattr(self.inner, k) != v for k, v in expected.items()) or self.inner._resume_from:
            raise ValueError('power profile requires native16 configuration')
        self.inner._power = PowerProfiles(directory, row)
        self.correction_age = self.inner._power

    @property
    def phase_log(self):
        return self.inner.phase_log

    def optimize(self, obj, init_params=None, random_seed=None, **kwargs):
        if self.used or kwargs or init_params is not None:
            raise ValueError('power profile forbids reuse or external starts')
        self.used = True
        profile = self.inner._power
        profile.initialize(obj)

        def gradients(objective, x, chunk_size):
            import jax.numpy as jnp
            parts, auxs, times = [], [], []
            for start in range(0, len(x), chunk_size):
                if objective.budget_exceeded:
                    raise HorizonReached
                loss, grad, aux = objective.vmap_value_and_grad_aux(x[start:start+chunk_size])
                parts.append((loss, grad, aux['is_feasible'], aux['penalty']))
                auxs.append(aux)
                times.extend([float(objective.time_steps[-1])]*len(loss))
            profile.last_auxiliary = auxs
            profile.last_times = np.asarray(times)
            return tuple(jnp.concatenate([part[i] for part in parts]) for i in range(4))

        self.inner._chunked_vg_aux = gradients
        try:
            return self.inner.optimize(obj, random_seed=random_seed)
        except HorizonReached:
            if not obj.budget_exceeded:
                raise
        finally:
            profile.finish()


def build(path, directory, row, seed):
    del seed
    source = source_text(path.read_text())
    module = ModuleType('followup_native_power_redistribution')
    module.__file__ = str(path)
    exec(compile(source, str(path)+':power', 'exec'), module.__dict__)
    row['algorithm_source'] = dict(original_sha256=ORIGINAL_SHA,
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), method='POWER_REDISTRIBUTION',
        initializer='native16', coordinate_lifetimes=True)
    return Algorithm(module, directory, row)


def verify(row, directory, pilot=False):
    from .power_audit import verify as audit
    return audit(row, directory, pilot)

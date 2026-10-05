"""Complete S213 plus bounded source-power or constraint-tangent replacement."""
import hashlib
from types import ModuleType
import numpy as np
from lab.reset_age.mixed import source_text as submitted_source
from .patch import ORIGINAL_SHA, source_text
from .policy import Policy


class HorizonReached(Exception):
    """The remaining half of a gradient wave is outside the scored horizon."""


class Algorithm:
    def __init__(self, module, directory, row, method, mechanics):
        self.module, self.inner = module, module.ParallelAdamSubmission()
        self.used = False
        expected = dict(n_chains=16, chunk_size=8, screen_pool=1024, reparam=False,
            deme2_frac=.5, deme_select='within', select_keep_moments=False,
            noise0=0., noise_final=0., polish_start=0., es_frac=0., polyak_ema=0.,
            penalty='default', kick_mode='donor', kick_diverse=True, crossover_frac=0.)
        if any(getattr(self.inner, k) != v for k, v in expected.items()) or self.inner._resume_from:
            raise ValueError('Sunday requires the submitted S configuration')
        self.inner._sunday = Policy(directory, row, method, mechanics)

    @property
    def correction_age(self):
        return self.inner.correction_age

    @property
    def phase_log(self):
        return self.inner.phase_log

    def optimize(self, obj, init_params=None, random_seed=None, **kwargs):
        if self.used or kwargs or init_params is not None:
            raise ValueError('Sunday forbids reuse, resume and external starts')
        self.used = True
        policy = self.inner._sunday
        policy.initialize(obj)

        def gradients(objective, x, chunk_size):
            import jax.numpy as jnp
            parts, auxs, times = [], [], []
            for start in range(0, len(x), chunk_size):
                if objective.budget_exceeded:
                    raise HorizonReached
                before = int(objective.eval_count)
                loss, grad, aux = objective.vmap_value_and_grad_aux(x[start:start+chunk_size])
                if int(objective.eval_count) - before != chunk_size:
                    if objective.budget_exceeded:
                        raise HorizonReached
                    raise ValueError('gradient Objective accounting differs')
                parts.append((loss, grad, aux['is_feasible'], aux['penalty']))
                auxs.append(aux)
                times.extend([float(objective.time_steps[-1])] * len(loss))
            policy.last_auxiliary, policy.last_times = auxs, np.asarray(times)
            return tuple(jnp.concatenate([p[i] for p in parts]) for i in range(4))

        self.inner._chunked_vg_aux = gradients
        try:
            return self.inner.optimize(obj, random_seed=random_seed)
        except HorizonReached:
            if not obj.budget_exceeded:
                raise
        finally:
            policy.finish()


def build(path, directory, row, seed, method='A', mechanics=False):
    del seed
    original = path.read_text()
    source = source_text(original)
    module = ModuleType('sunday_s_plus_bounded_intervention')
    module.__file__ = str(path)
    exec(compile(source, str(path)+':sunday', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=ORIGINAL_SHA,
        submitted_fork_sha256=hashlib.sha256(submitted_source(original).encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), correction_age_enabled='mixed',
        initializer='submission213', method=method)
    row['algorithm_source'] = module.source_fork
    return Algorithm(module, directory, row, method, mechanics)


def verify(row, directory, pilot=False):
    from .validation import verify as validate
    return validate(row, directory, pilot)

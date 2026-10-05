"""Reuse the tested native execution boundary, with observation-only probe hooks."""
import hashlib
from types import ModuleType
from lab.reset_age.mixed import source_text as submitted_source
from lab.sunday_power.algorithm import Algorithm as NativeBoundary
from lab.sunday_power.patch import ORIGINAL_SHA
from .policy import Policy


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('S reference changed')
    text = submitted_source(original)
    changes = [
        ('        obj.start_logging()',
         '        obj.warmup_vmap_value_aux(batch_size=8)\n        obj.start_logging()'),
        ('\n        m = jnp.zeros_like(X)\n',
         '\n        self._sunday.started(obj, X)\n        m = jnp.zeros_like(X)\n'),
        ('            pen_np = np.asarray(pen_j, dtype=np.float64)',
         '            pen_np = np.asarray(pen_j, dtype=np.float64)\n'
         '            self._sunday.evaluated(obj, X, m, v, self.correction_age,\n'
         '                step, losses_np, feas_np, best_x, best_merit)'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('native observer anchor differs')
        text = text.replace(before, after, 1)
    return text


def build(path, directory, row, seed, method='S', mechanics=False):
    del seed
    original = path.read_text()
    source = source_text(original)
    module = ModuleType('night_independent_refinement')
    module.__file__ = str(path)
    exec(compile(source, str(path)+':night', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=ORIGINAL_SHA,
        submitted_fork_sha256=hashlib.sha256(submitted_source(original).encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), correction_age_enabled='mixed',
        initializer='submission213', method=method)
    row['algorithm_source'] = module.source_fork
    # NativeBoundary verifies all S knobs and retains the existing chunk/horizon semantics.
    alg = NativeBoundary(module, directory, row, 'A', mechanics)
    del row['bounded_intervention']
    alg.inner._sunday = Policy(directory, row, method, mechanics)
    return alg


def verify(row, directory, pilot=False):
    from .validation import verify as validate
    return validate(row, directory, pilot)

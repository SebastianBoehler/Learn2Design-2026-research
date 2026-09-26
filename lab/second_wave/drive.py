"""Native16 search with charged conditional physical profiles on slots8–15.

This deliberately replaces the review's STRATA initializer with exact native
initialization. Native optimizer/population rules remain; accepted coordinates
alone start fresh bias-correction lifetimes until a native memory-reset event.
"""
import hashlib
from types import ModuleType
import numpy as np
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.patch import source_text as native_source
from lab.public_reference.screen_audit import retain
from .drive_profiles import Profiles

ORIGINAL_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('DRIVE native source fingerprint differs')
    text = native_source(original, False)
    changes = [
        ('        obj.start_logging()',
         '        obj.warmup_vmap_value_aux(batch_size=8)\n        obj.start_logging()'),
        ('\n        m = jnp.zeros_like(X)\n',
         '\n        self._drive.started(obj, X)\n        m = jnp.zeros_like(X)\n'),
        ('        while not obj.budget_exceeded:\n            step += 1',
         '        while not obj.budget_exceeded:\n'
         '            X, m, v = self._drive.before(obj, X, m, v, step)\n'
         '            if obj.budget_exceeded:\n                break\n'
         '            step += 1'),
        ('            vhat = v / (1 - self.b2 ** correction_step)',
         '            vhat = v / (1 - self.b2 ** correction_step)\n'
         '            profile_step = step - jnp.asarray(self._drive.offset)\n'
         '            profiled = jnp.asarray(self._drive.offset > 0)\n'
         '            mhat = jnp.where(profiled, m / (1 - self.b1 ** profile_step), mhat)\n'
         '            vhat = jnp.where(profiled, v / (1 - self.b2 ** profile_step), vhat)'),
        ('            losses_np = np.asarray(losses, dtype=np.float64)',
         '            self._drive.evaluated(obj, X, m, v, step, losses, grads, feas_j, pen_j)\n'
         '            losses_np = np.asarray(losses, dtype=np.float64)'),
        ('                    self.correction_age.clear("selection",',
         '                    self._drive.reset(replaced if self.select_keep_moments else np.arange(B), step)\n'
         '                    self.correction_age.clear("selection",'),
        ('                    self.correction_age.clear("kick", kick_idx, step, prog)',
         '                    self.correction_age.clear("kick", kick_idx, step, prog)\n'
         '                    self._drive.reset(kick_idx, step)'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('DRIVE source anchor not unique: '+before[:60])
        text = text.replace(before, after, 1)
    return text


def build(path, directory, row, seed):
    del seed  # Native optimizer seed is supplied to optimize; profiles deterministic.
    original = path.read_text()
    text = source_text(original)
    module = ModuleType('second_wave_native_drive')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':drive', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=ORIGINAL_SHA,
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), method='DRIVE',
        native_bias_correction=True, profile_coordinate_reset=True)
    algorithm = FreshAlgorithm(module)
    inner = algorithm.inner
    expected = dict(n_chains=16, chunk_size=8, screen_chunk=32, screen_pool=1024,
        screen_diverse=64, reparam=False, select_keep_moments=False,
        noise0=0., noise_final=0., polish_start=0.)
    if any(getattr(inner, name) != value for name, value in expected.items()) or inner._resume_from:
        raise ValueError('unsupported DRIVE native configuration')
    row['algorithm_source'] = module.source_fork
    row['method_mechanism'] = dict(method='DRIVE', initializer='native16',
        comparator='N426', profile_slots=list(range(8, 16)),
        scope_change='native16 replaces the research sketch STRATA initialization')
    inner._drive = Profiles(directory, row)
    screen = inner._screen_once

    def observe_screen(obj, *args, **kwargs):
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        if len(result) != 3 or result[2] is None:
            raise ValueError('native screen fingerprints missing')
        candidates, merits, fingerprints = map(np.asarray, result)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        feasible = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(candidates) != 1024 or len(losses) != 1024:
            raise ValueError('native screen incomplete')
        row['initial_screen'] = retain(directory/'initial-screen.npz', dict(candidates=candidates,
            merits=merits, losses=losses, feasible=feasible, fingerprints=fingerprints))
        return result

    inner._screen_once = observe_screen
    optimize = algorithm.optimize

    def run(obj, init_params=None, random_seed=None, **kwargs):
        if algorithm.used:
            raise ValueError('each DRIVE build represents one retained arm')
        inner._drive.initialize(obj)
        return optimize(obj, init_params=init_params, random_seed=random_seed, **kwargs)

    algorithm.optimize = run
    return algorithm


def verify(row, directory, pilot=False):
    from .drive_audit import verify as validate
    return validate(row, directory, pilot)

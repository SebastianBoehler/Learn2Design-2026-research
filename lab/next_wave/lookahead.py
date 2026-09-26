"""Five-step, half-interpolation Lookahead around the exact submitted S policy."""
import hashlib
from types import ModuleType
import numpy as np
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.mixed import source_text as submitted_source
from lab.public_reference.screen_audit import retain
from .lookahead_state import State


MECHANISM = dict(method='L', native_screen=1024, chains=16, period=5, alpha=.5,
    moments='retain across interpolation; submitted event semantics unchanged',
    anchors='reset on rescue, kick, and submitted global selection clear',
    proposals=0, nominal_seconds=14400)


def source_text(original):
    text = submitted_source(original)
    hooks = [
        ('            losses_np = np.asarray(losses, dtype=np.float64)',
         '            self._lookahead.evaluated(step, obj, X, m, v, self.correction_age.ages,\n'
         '                losses, grads, feas_j, pen_j)\n'
         '            losses_np = np.asarray(losses, dtype=np.float64)'),
        ('            # --- ES stream: last es_count chains explore around the elite mean ---',
         '            X = jnp.asarray(self._lookahead.advance(step, X, m, v, self.correction_age.ages))\n\n'
         '            # --- ES stream: last es_count chains explore around the elite mean ---'),
        ('                X = jnp.asarray(Xnp)\n\n            # --- Polyak',
         '                X = jnp.asarray(Xnp)\n'
         '                self._lookahead.reset("rescue", step, np.flatnonzero(bad), X, m, v,\n'
         '                    self.correction_age.ages)\n\n            # --- Polyak'),
        ('                    self.correction_age.clear("selection",\n'
         '                        replaced if self.select_keep_moments else np.arange(B), step, prog)',
         '                    self.correction_age.clear("selection",\n'
         '                        replaced if self.select_keep_moments else np.arange(B), step, prog)\n'
         '                    self._lookahead.reset("selection", step, np.arange(B), X, m, v,\n'
         '                        self.correction_age.ages)'),
        ('                    self.correction_age.clear("kick", kick_idx, step, prog)',
         '                    self.correction_age.clear("kick", kick_idx, step, prog)\n'
         '                    self._lookahead.reset("kick", step, kick_idx, X, m, v,\n'
         '                        self.correction_age.ages)'),
        ('            if self._ckpt_path and (time.perf_counter()',
         '            self._lookahead.end_wave(X)\n\n'
         '            if self._ckpt_path and (time.perf_counter()'),
    ]
    for before, after in hooks:
        if text.count(before) != 1:
            raise ValueError('Lookahead source anchor differs: '+before[:65])
        text = text.replace(before, after, 1)
    return text


def load(path):
    original = path.read_text()
    text = source_text(original)
    module = ModuleType('submitted_s_lookahead')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':lookahead', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        submitted_fork_sha256=hashlib.sha256(submitted_source(original).encode()).hexdigest(),
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), correction_age_enabled='mixed')
    return module


class Algorithm(FreshAlgorithm):
    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if self.used:
            raise ValueError('Lookahead campaign instance may only run once')
        try:
            return super().optimize(objective, init_params, random_seed, **kwargs)
        finally:
            self.inner._lookahead.finish()


def build(path, directory, row, seed):
    del seed  # S has no additional proposal random stream.
    algorithm = Algorithm(load(path))
    inner = algorithm.inner
    expected = dict(n_chains=16, screen_pool=1024, es_frac=0., polyak_ema=0.,
        select_keep_moments=False, polish_start=0., noise0=0., noise_final=0.,
        crossover_frac=0., deme_select='within', deme2_frac=.5,
        screen_cascade=0, screen_diverse=64, screen_fp='')
    if any(getattr(inner, key) != value for key, value in expected.items()):
        raise ValueError('unsupported submitted S configuration')
    inner._lookahead = State(directory, row)
    row['method_mechanism'] = dict(MECHANISM)
    row['algorithm_source'] = algorithm.module.source_fork
    row['proposal'] = dict(method='none', evaluations=0, generations=0)
    screen, gradient = algorithm._screen_once, algorithm._chunked_vg_aux

    def acquire(obj, *args, **kwargs):
        if 'initial_screen' in row:
            raise ValueError('Lookahead acquisition may run only once')
        before = len(obj.loss_history)
        result = screen(obj, *args, **kwargs)
        losses = np.concatenate([np.asarray(v).reshape(-1) for v in obj.loss_history[before:]])
        flags = np.concatenate([np.asarray(v).reshape(-1) for v in obj.is_feasible_history[before:]])
        if len(result[0]) != 1024 or len(losses) != 1024:
            raise ValueError('submitted native screen incomplete')
        values = dict(candidates=np.asarray(result[0]), merits=np.asarray(result[1]),
                      losses=losses, feasible=flags)
        if len(result) == 3 and result[2] is not None:
            values['fingerprints'] = np.asarray(result[2])
        row['lookahead_audit']['bounds'] = np.asarray(obj.bounds).tolist()
        row['initial_screen'] = retain(directory/'initial-screen.npz', values)
        return result

    def observe(obj, points, *args, **kwargs):
        if 'initial_screen' not in row:
            raise ValueError('gradient before native acquisition')
        if 'selected_starts' not in row:
            if obj.eval_count != 1024 or len(points) != 16:
                raise ValueError('extra acquisition or incorrect starts')
            row['selected_starts'] = retain(directory/'selected-starts.npz', dict(candidates=np.asarray(points)))
        before = int(obj.eval_count)
        first_log = len(obj.loss_history)
        result = gradient(obj, points, *args, **kwargs)
        inner._lookahead.evaluation_counts = (before, int(obj.eval_count))
        times = np.full(16, np.inf)
        logged = [float(t) for t, loss in zip(obj.time_steps[first_log:],
                  obj.loss_history[first_log:], strict=True) for _ in np.asarray(loss).reshape(-1)]
        if len(logged) != int(obj.eval_count)-before or len(logged) > 16:
            raise ValueError('gradient timestamps differ from actual evaluation count')
        times[:len(logged)] = logged
        inner._lookahead.evaluation_times = times
        return result

    algorithm._screen_once, algorithm._chunked_vg_aux = acquire, observe
    return algorithm


def verify(row, directory, pilot=False):
    from .lookahead_validation import verify as validate
    return validate(row, directory, pilot)

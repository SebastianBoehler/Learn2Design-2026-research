"""Attributed native recipe with one correction-age contrast and shared observation."""
import hashlib
from types import ModuleType


def source_text(original, corrected):
    changes = [
        ('        while not obj.budget_exceeded:\n            step += 1',
         '        from lab.reset_age.state import CorrectionAge\n'
         '        if self._resume_from:\n'
         '            raise ValueError("reset-age campaign forbids resume")\n'
         f'        self.correction_age = CorrectionAge(B, corrected={corrected!r})\n'
         '        while not obj.budget_exceeded:\n            step += 1'),
        ('            mhat = m / (1 - self.b1 ** step)\n'
         '            vhat = v / (1 - self.b2 ** step)',
         '            correction_step = self.correction_age.advance(step)\n'
         '            mhat = m / (1 - self.b1 ** correction_step)\n'
         '            vhat = v / (1 - self.b2 ** correction_step)'),
        ('            X = X - upd',
         '            self.correction_age.observe(upd, g, losses_np, feas_np, prog, obj.time_elapsed)\n'
         '            X = X - upd'),
        ('                    self.phase_log.append(\n'
         '                    ' + '    f"select@',
         '                    self.correction_age.clear("selection",\n'
         '                        replaced if self.select_keep_moments else np.arange(B), step, prog)\n'
         '                    self.phase_log.append(\n'
         '                    ' + '    f"select@'),
        ('                    v = jnp.where(jnp.isin(np.arange(B), kick_idx)[:, None], 0.0, v)',
         '                    v = jnp.where(jnp.isin(np.arange(B), kick_idx)[:, None], 0.0, v)\n'
         '                    self.correction_age.clear("kick", kick_idx, step, prog)'),
    ]
    text = original
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('native reset-age source anchor is not unique: ' + before[:60])
        text = text.replace(before, after, 1)
    return text


def fork_identity(path, corrected):
    original = path.read_text()
    changed = source_text(original, corrected)
    return dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
                fork_sha256=hashlib.sha256(changed.encode()).hexdigest(),
                changed_expressions=5, correction_age_enabled=corrected,
                shared_instrumentation=True)


def load(path, corrected):
    module = ModuleType('native_rank4_reset_age_' + str(corrected))
    module.__file__ = str(path)
    exec(compile(source_text(path.read_text(), corrected), str(path)+':reset-age', 'exec'), module.__dict__)
    module.source_fork = fork_identity(path, corrected)
    return module

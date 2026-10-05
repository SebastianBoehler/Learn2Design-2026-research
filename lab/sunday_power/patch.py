"""S213 source with bounded interventions only at native replacement sites."""
import hashlib
from lab.reset_age.mixed import source_text as submitted_source

ORIGINAL_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'


def source_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('Sunday requires the preserved S reference source')
    text = submitted_source(original)
    changes = [
        ('        obj.start_logging()',
         '        obj.warmup_vmap_value_aux(batch_size=8)\n        obj.start_logging()'),
        ('\n        m = jnp.zeros_like(X)\n',
         '\n        self._sunday.started(obj, X)\n        m = jnp.zeros_like(X)\n'),
        ('            pen_np = np.asarray(pen_j, dtype=np.float64)',
         '            pen_np = np.asarray(pen_j, dtype=np.float64)\n'
         '            self._sunday.evaluated(obj, X, m, v, self.correction_age,\n'
         '                step, losses_np, feas_np)'),
        ('                    self.correction_age.clear("selection",\n'
         '                        replaced if self.select_keep_moments else np.arange(B), step, prog)',
         '                    self.correction_age.clear("selection",\n'
         '                        replaced if self.select_keep_moments else np.arange(B), step, prog)\n'
         '                    X, m, v = self._sunday.replace("selection", obj, X, m, v,\n'
         '                        best_x, best_merit, self.correction_age, replaced, step, prog)'),
        ('                    self._chain_kick_prog[kick_idx] = prog',
         '                    self._chain_kick_prog[kick_idx] = prog\n'
         '                    X, m, v = self._sunday.replace("kick", obj, X, m, v,\n'
         '                        best_x, best_merit, self.correction_age, kick_idx, step, prog)'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('Sunday source anchor differs: ' + before[:70])
        text = text.replace(before, after, 1)
    return text

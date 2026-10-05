"""Exact native-source fork with archive rescue and slot-local correction ages."""
import hashlib
from pathlib import Path
from types import ModuleType

from lab.final_round_sg.algorithm import Algorithm as ParentAlgorithm, ORIGINAL_SHA
from lab.reset_age.patch import source_text
from .policy import Policy


def fork_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('F5 native reference source differs')
    text = source_text(original, corrected=True)
    changes = [
        ('        while not obj.budget_exceeded:\n            step += 1',
         '        while not obj.budget_exceeded:\n'
         '            X, m, v = self._sg.boundary(obj, self, X, m, v,\n'
         '                best_x, best_merit, selected, key, step, cs)\n'
         '            if obj.budget_exceeded:\n                break\n'
         '            step += 1'),
        ('            X = X - upd',
         '            X = X - upd\n'
         '            self._sg.next_update(obj, self, X, m, v, g, upd,\n'
         '                step, correction_step, key, selected, best_x, best_merit)'),
    ]
    for before, after in changes:
        if text.count(before) != 1:
            raise ValueError('F5 source hook anchor differs')
        text = text.replace(before, after, 1)
    return text


class Algorithm(ParentAlgorithm):
    def get_execution_evidence(self):
        if self._policy is None:
            return dict(method='F5', qualification=self._qualification,
                        mechanism_executed=False, events_attempted=0)
        return self._policy.report()

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs or init_params is not None:
            raise ValueError('F5 does not accept undeclared init/resume/overrides')
        if self._evidence_directory is None:
            raise ValueError('F5 requires an explicit evidence directory')
        if self._evidence_directory.exists():
            raise FileExistsError('F5 evidence directory must be new')
        self.inner = self.module.ParallelAdamSubmission()
        self.used = True
        self._policy = Policy(self._evidence_directory, self.module.source_fork, self._qualification)
        self.inner._sg = self._policy
        try:
            return self.inner.optimize(objective, random_seed=random_seed)
        finally:
            self._policy.finalize(objective)


def load(path):
    path = Path(path)
    text = fork_text(path.read_text())
    module = ModuleType('native_feasible_archive_rescue_F5')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':F5', 'exec'), module.__dict__)
    module.source_fork = dict(method='F5', original_sha256=ORIGINAL_SHA,
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), correction_age_enabled=True,
        correction_policy='slot-local age; reset on native moment clears and F5 insertion',
        wrapper_changes=['slot-local correction', 'budgeted physical coordinate/archive rescue',
                         'feasibility-verified active insertion', 'verified first child update'])
    return Algorithm(module)

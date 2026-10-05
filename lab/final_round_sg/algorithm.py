"""Source-bound SG hooks around the unchanged native global correction clock."""
import hashlib
from pathlib import Path
from types import ModuleType

from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.patch import source_text as native_source

from .policy import Policy

ORIGINAL_SHA = '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3'
N_SHA = 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'


def fork_text(original):
    if hashlib.sha256(original.encode()).hexdigest() != ORIGINAL_SHA:
        raise ValueError('SG native reference source differs')
    text = native_source(original, corrected=False)
    if hashlib.sha256(text.encode()).hexdigest() != N_SHA:
        raise ValueError('SG inherited N patch differs')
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
            raise ValueError('SG source hook anchor differs')
        text = text.replace(before, after, 1)
    return text


class Algorithm(FreshAlgorithm):
    def __init__(self, module):
        super().__init__(module)
        self._evidence_directory = None
        self._qualification = False
        self._policy = None

    def set_evidence_directory(self, directory):
        self._evidence_directory = Path(directory).resolve()

    def set_qualification_mode(self):
        self._qualification = True

    def get_execution_evidence(self):
        if self._policy is None:
            return dict(method='SG', qualification=self._qualification,
                        mechanism_executed=False, events_attempted=0)
        return self._policy.report()

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs or init_params is not None:
            raise ValueError('SG does not accept undeclared init/resume/overrides')
        if self._evidence_directory is None:
            raise ValueError('SG requires an explicit evidence directory')
        if self._evidence_directory.exists():
            raise FileExistsError('SG evidence directory must be new')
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
    module = ModuleType('native_clock_scaled_sparse_SG')
    module.__file__ = str(path)
    exec(compile(text, str(path)+':SG', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=ORIGINAL_SHA, parent_N_fork_sha256=N_SHA,
        fork_sha256=hashlib.sha256(text.encode()).hexdigest(), method='SG',
        correction_age_enabled=False, shared_instrumentation=False,
        wrapper_changes=['SG boundary and next-update hooks'],
        correction_policy='fresh selected moments with inherited global scalar correction')
    return Algorithm(module)

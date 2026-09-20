"""Fixed 50/50 correction portfolio; original reset-age scientific files stay frozen."""
import hashlib
from types import ModuleType
import numpy as np
from .state import CorrectionAge
from .patch import source_text as reset_source


class MixedCorrectionAge(CorrectionAge):
    def __init__(self, slots, corrected):
        if slots != 16 or corrected not in (True, 'mixed'):
            raise ValueError('mixed correction requires exactly16 slots and fixed policy')
        super().__init__(slots, corrected='mixed')

    def advance(self, step):
        ages = super().advance(step)
        return np.where(np.arange(16)[:, None] % 2 == 0, ages, step)

    def report(self):
        return dict(super().report(), corrected_slots=list(range(0, 16, 2)))


def source_text(original):
    text = reset_source(original, True)
    before = 'from lab.reset_age.state import CorrectionAge'
    if text.count(before) != 1:
        raise ValueError('mixed correction import anchor differs')
    return text.replace(before, 'from lab.reset_age.mixed import MixedCorrectionAge as CorrectionAge', 1)


def fork_identity(path):
    original = path.read_text()
    return dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
                fork_sha256=hashlib.sha256(source_text(original).encode()).hexdigest(),
                changed_expressions=5, correction_age_enabled='mixed',
                shared_instrumentation=True, corrected_slots=list(range(0, 16, 2)))


def load(path):
    module = ModuleType('native_rank4_mixed_age')
    module.__file__ = str(path)
    exec(compile(source_text(path.read_text()), str(path)+':mixed-age', 'exec'), module.__dict__)
    module.source_fork = fork_identity(path)
    return module

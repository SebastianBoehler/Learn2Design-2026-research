"""Add the frozen R initial refinement to the frozen native-clock recipe."""
import hashlib
from types import ModuleType

ANCHOR = '            if self.screen_diverse > B:\n'
REFINEMENT = ('            from lab.probe_allocation.variants import refine\n'
              "            C, merits, fps = refine(self,obj,C,merits,cs,'R')\n")


def with_refinement(native_source):
    if native_source.count(ANCHOR) != 1:
        raise ValueError('native refinement source anchor is not unique')
    return native_source.replace(ANCHOR, REFINEMENT + ANCHOR, 1)


def source_text(original):
    from lab.reset_age.patch import source_text as native_source
    return with_refinement(native_source(original, corrected=False))


def load(path):
    from lab.reset_age.algorithm import FreshAlgorithm
    original = path.read_text()
    source = source_text(original)
    module = ModuleType('native_clock_initial_refinement_NR')
    module.__file__ = str(path)
    exec(compile(source, str(path) + ':NR', 'exec'), module.__dict__)
    module.source_fork = dict(
        original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), method='NR',
        correction_age_enabled=False, shared_instrumentation=True,
        initial_refinement=dict(method='R', candidates=64, steps=24,
                                evaluated_points=1536, return_state='best_points',
                                main_moments='fresh'))
    return FreshAlgorithm(module)

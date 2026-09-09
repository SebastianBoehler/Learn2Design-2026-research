"""One source-bound change to the native initial diversity metric."""
import hashlib
from types import ModuleType

ORIGINAL = '                Cn = (C[cand] - lb_s[None, :]) / rng_s2[None, :]'
REPLACEMENT = '                Cn = C[cand]'


def variant_source(source):
    if source.count(ORIGINAL) != 1:
        raise ValueError('native initial-diversity expression is not unique')
    return source.replace(ORIGINAL, REPLACEMENT, 1)


def load(path):
    original = path.read_text()
    source = variant_source(original)
    module = ModuleType('native_rank4_logit_diversity')
    module.__file__ = str(path)
    exec(compile(source, str(path) + ':logit-diversity', 'exec'), module.__dict__)
    return module, {'original_sha256': hashlib.sha256(original.encode()).hexdigest(),
                    'fork_sha256': hashlib.sha256(source.encode()).hexdigest(),
                    'changed_expressions': 1}

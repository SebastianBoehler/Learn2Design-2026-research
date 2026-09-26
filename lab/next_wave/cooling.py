"""Candidate C: exact protected P policy with update-index learning-rate cooling."""
import ast
import hashlib
import math

import numpy as np

from . import portfolio
from .state_io import load_record

METHOD = 'UPDATE_COOLING'
DECAY_WAVES = 7000
P_FORK_SHA256 = '94e3a17e484fc14a9dda6d1fc6a98ae49811e850e5c4dfa5714fa9f7a2052ed2'
FORK_SHA256 = '22079ca9c1c76cd3f1820549c47765c19d3faade44fe3d3fa805418b2f2126c2'
LR_ASSIGNMENT = '            lr_t = self.lr * (self.lr_final_frac + (1 - self.lr_final_frac) * (1 - q))'
C_ASSIGNMENT = '            lr_t = self._cooling_rate(step - 1, prog)'


def alpha(k):
    """k is the number of completed updates before the current update, starting at0."""
    if type(k) is not int or k < 0:
        raise ValueError('cooling requires a nonnegative integer update index')
    return .2 * (.1 + .9 * max(0., 1. - k / DECAY_WAVES))


def source_text(original):
    text = portfolio.source_text(original)
    if hashlib.sha256(text.encode()).hexdigest() != P_FORK_SHA256:
        raise ValueError('cooling requires the registered protected P source')
    if text.count(LR_ASSIGNMENT) != 1:
        raise ValueError('cooling learning-rate source anchor differs')
    return text.replace(LR_ASSIGNMENT, C_ASSIGNMENT, 1)


def specification():
    return dict(version=1, clock='completed_gradient_waves', decay_waves=DECAY_WAVES,
                initial_alpha=.2, final_fraction=.1, budget_seconds=14400)


class Schedule:
    """Observe the existing progress sample; never read a clock or call Objective."""
    def __init__(self, row):
        self.record = row['cooling'] = dict(specification(), trace=[])

    def __call__(self, k, progress):
        trace = self.record['trace']
        if k != len(trace) or not math.isfinite(progress) or progress < 0:
            raise ValueError('cooling update sequence or progress differs')
        if trace and progress < trace[-1][2]:
            raise ValueError('cooling progress moved backwards')
        value = alpha(k)
        trace.append([k, value, float(progress)])
        return value


def build(path, directory, row, seed):
    algorithm = portfolio.build(path, directory, row, seed)
    original = path.read_text()
    changed = source_text(original)
    # P loads a private module/class for every build. Replace only that class's
    # optimize function; keep its construction, acquisition closures and globals.
    tree = ast.parse(changed)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef)
               and n.name == 'ParallelAdamSubmission')
    optimize = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'optimize')
    namespace = dict(algorithm.module.__dict__)
    exec(compile(ast.Module(body=[optimize], type_ignores=[]), str(path)+':update-cooling', 'exec'), namespace)
    type(algorithm.inner).optimize = namespace['optimize']
    algorithm.inner._cooling_rate = Schedule(row)
    fork = dict(row['algorithm_source'], portfolio_fork_sha256=P_FORK_SHA256,
                fork_sha256=hashlib.sha256(changed.encode()).hexdigest(),
                learning_rate_schedule=specification())
    algorithm.module.source_fork = row['algorithm_source'] = fork
    row['method_mechanism']['method'] = METHOD
    return algorithm


def verify_trace(record):
    expected = specification()
    if {k: v for k, v in record.items() if k != 'trace'} != expected:
        raise ValueError('cooling specification differs')
    trace = record['trace']
    if not isinstance(trace, list) or not trace:
        raise ValueError('cooling update trace missing')
    last = -1.
    for k, event in enumerate(trace):
        if (not isinstance(event, list) or len(event) != 3 or
                type(event[0]) is not int or event[0] != k or event[1] != alpha(k) or
                not math.isfinite(event[2]) or event[2] < max(0., last)):
            raise ValueError('cooling trace differs from executed update schedule')
        last = event[2]
    return len(trace)


def verify_first_update(first, second):
    """Reconstruct the actual first fresh Adam displacement, without scoring."""
    if int(first['step']) != 1 or int(second['step']) != 2:
        raise ValueError('cooling requires adjacent first evaluated states')
    for name in ('m', 'v', 'age'):
        if np.any(first[name] != 0):
            raise ValueError('cooling first state is not fresh')
    np.testing.assert_array_equal(first['lineage'], second['lineage'])
    g = np.where(np.isfinite(first['grad']), first['grad'], 0.)
    g *= np.minimum(1., 1. / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
    expected = first['x'] - alpha(0) * g / (np.abs(g) + 1e-8)
    np.testing.assert_allclose(second['x'], expected, rtol=0, atol=2e-12,
                               err_msg='actual first displacement does not use update cooling')


def verify(row, directory, pilot=False):
    if row['method_mechanism']['method'] != METHOD:
        raise ValueError('cooling method differs')
    source = row['algorithm_source']
    if (source.get('portfolio_fork_sha256') != P_FORK_SHA256 or
            source.get('fork_sha256') != FORK_SHA256 or
            source.get('learning_rate_schedule') != specification()):
        raise ValueError('cooling source identity differs')
    updates = verify_trace(row['cooling'])
    reference = dict(row, method_mechanism=dict(row['method_mechanism'], method='PORTFOLIO'))
    result = portfolio.verify(reference, directory, pilot)
    first = {}
    for record in row['portfolio_audit']['states']:
        if record['kind'] != 'evaluated-before-update':
            continue
        state = load_record(directory, record)
        step = int(state['step'])
        if not 1 <= step <= updates:
            raise ValueError('evaluated state has no cooling update record')
        if step in (1, 2):
            if step in first:
                raise ValueError('duplicate first cooling state')
            first[step] = state
    if set(first) != {1, 2}:
        raise ValueError('cooling needs paired first-step telemetry')
    verify_first_update(first[1], first[2])
    return dict(result, learning_rate_schedule=specification(), updates_checked=updates,
                first_update_reconstructed=True)

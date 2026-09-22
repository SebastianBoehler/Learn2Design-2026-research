"""Bounded scalar-output tolerance with exact parameter, feasibility and rank guards."""
import hashlib
import json
from pathlib import Path

import numpy as np
from lab.public_reference.screen_audit import array_identity
from lab.proposal_followup.validate import arrays

ATOL = 1e-12
DIAGNOSTIC = 'initialization-numerical-diagnostic.json'
VALUES = Path(__file__).with_name('control-values.npz')


def compare_values(actual, reference, name):
    if actual.shape != reference.shape or actual.dtype != reference.dtype:
        raise ValueError(name + ' shape or dtype differs')
    for category in (np.isnan, np.isposinf, np.isneginf):
        if not np.array_equal(category(actual), category(reference)):
            raise ValueError(name + ' nonfinite category differs')
    finite = np.isfinite(reference)
    difference = np.abs(actual[finite] - reference[finite])
    maximum = float(difference.max()) if difference.size else 0.
    if maximum > ATOL:
        raise ValueError(f'{name} absolute difference {maximum} exceeds {ATOL}')
    for kind in (('stable', None) if name == 'merits' else ()):
        left = np.argsort(actual, kind=kind) if kind else np.argsort(actual)
        right = np.argsort(reference, kind=kind) if kind else np.argsort(reference)
        if not np.array_equal(left, right):
            raise ValueError(name + ' full ' + str(kind or 'default') + ' ranking differs')
    return dict(max_abs_difference=maximum, finite_count=int(finite.sum()),
                changed_finite_count=int(np.count_nonzero(difference)),
                nan_count=int(np.isnan(reference).sum()),
                positive_infinity_count=int(np.isposinf(reference).sum()),
                negative_infinity_count=int(np.isneginf(reference).sum()),
                ranking_checked=name == 'merits',
                stable_rank_equal=True if name == 'merits' else None,
                default_rank_equal=True if name == 'merits' else None)


def matched(directory, row, control, values=VALUES):
    directory, values = Path(directory), Path(values)
    topology = row['assignment']['topology_seed']
    if row['assignment']['index'] not in (0, 1) or row['method'] != 'QN' or topology not in (423, 424):
        raise ValueError('repair restricted to QN arms 0 and 1')
    if row['identity'] != control['identity']:
        raise ValueError('base, seeds or diagnostic population differ')
    if row['initialization_source']['parent_native'] != control['algorithm_source']:
        raise ValueError('native parent fork differs')
    screen = row['initial_screen']['arrays']
    reference = control['initial_screen']['arrays']
    if set(screen) != set(reference) or set(screen) != {'candidates', 'merits', 'losses', 'feasible', 'fingerprints'}:
        raise ValueError('initial screen keys differ')
    for key in screen:
        if set(screen[key]) != set(reference[key]):
            raise ValueError('screen array metadata keys differ')
        if key in ('losses', 'merits'):
            if {k: v for k, v in screen[key].items() if k != 'sha256'} != {k: v for k, v in reference[key].items() if k != 'sha256'}:
                raise ValueError(key + ' shape or dtype metadata differs')
        elif screen[key] != reference[key]:
            raise ValueError('exact native ' + key + ' differs')
    if row['selected_starts']['arrays'] != control['selected_starts']['arrays']:
        raise ValueError('exact native selected starts differ')
    arrays(directory, row['initial_screen'])
    arrays(directory, row['selected_starts'])
    diagnostics = {}
    with np.load(values, allow_pickle=False) as controls, np.load(directory / row['initial_screen']['file'], allow_pickle=False) as actual:
        if set(controls.files) != {'losses_423', 'merits_423', 'losses_424', 'merits_424'}:
            raise ValueError('numeric control inventory differs')
        for name in ('losses', 'merits'):
            expected = controls[f'{name}_{topology}']
            if array_identity(expected) != reference[name]:
                raise ValueError('numeric reference hash differs')
            diagnostics[name] = dict(compare_values(actual[name], expected, name),
                                     actual_array=array_identity(actual[name]),
                                     reference_array=array_identity(expected))
    return dict(status='passed', topology_seed=topology, absolute_tolerance=ATOL,
                relative_tolerance=0., exact_other_screen_arrays=True,
                exact_selected_starts=True, exact_identity_and_parent_fork=True,
                initial_screen_sha256=row['initial_screen']['sha256'],
                selected_starts_sha256=row['selected_starts']['sha256'],
                control_values_sha256=hashlib.sha256(values.read_bytes()).hexdigest(),
                numeric_arrays=diagnostics)


def validated(directory, source, index, controls):
    if type(index) is not int or index not in (0, 1):
        raise ValueError('repair restricted to QN indices')
    from lab.architecture_search import validate as original
    previous = original.matched
    def checked(row, control):
        report = matched(directory, row, control)
        if json.loads((Path(directory) / DIAGNOSTIC).read_text()) != report:
            raise ValueError('retained numeric diagnostic differs')
    original.matched = checked
    try:
        return original.validated(directory, source, index, controls)
    finally:
        original.matched = previous

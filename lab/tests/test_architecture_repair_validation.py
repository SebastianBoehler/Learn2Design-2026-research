"""A narrow scalar tolerance must not admit changed problems, ranks or starts."""
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from lab.architecture_repair.validation import DIAGNOSTIC, compare_values, matched
from lab.public_reference.screen_audit import retain


def reseal(directory, filename, arrays):
    path = directory / filename
    if path.exists():
        path.unlink()
    return retain(path, arrays)


@pytest.fixture
def evidence(tmp_path):
    candidates = np.arange(3072, dtype=float).reshape(1024, 3)
    screen = dict(candidates=candidates, losses=np.arange(1024, dtype=float) / 1000.,
                  merits=np.arange(1024, dtype=float) / 1000.,
                  feasible=np.ones(1024, dtype=bool), fingerprints=candidates / 100.)
    initial = retain(tmp_path / 'screen.npz', screen)
    selected = retain(tmp_path / 'starts.npz', {'candidates': candidates[:16]})
    control = dict(identity={'base_hash': 'base', 'topology_seed': 423},
                   algorithm_source={'original_sha256': 'a', 'fork_sha256': 'b'},
                   initial_screen=initial, selected_starts=selected)
    row = dict(assignment={'index': 0, 'topology_seed': 423}, method='QN',
               identity=copy.deepcopy(control['identity']),
               initialization_source={'parent_native': copy.deepcopy(control['algorithm_source'])},
               initial_screen=copy.deepcopy(initial), selected_starts=copy.deepcopy(selected))
    values = tmp_path / 'control-values.npz'
    np.savez(values, losses_423=screen['losses'], merits_423=screen['merits'],
             losses_424=screen['losses'], merits_424=screen['merits'])
    return tmp_path, screen, row, control, values


def test_tiny_numeric_drift_is_accepted_with_exact_rank_and_full_file_checks(evidence):
    directory, screen, row, control, values = evidence
    screen['losses'] += 1e-13
    screen['merits'] += 1e-13
    row['initial_screen'] = reseal(directory, 'screen.npz', screen)
    report = matched(directory, row, control, values)
    assert report['status'] == 'passed'
    assert report['relative_tolerance'] == 0
    for key in ('losses', 'merits'):
        assert report['numeric_arrays'][key]['max_abs_difference'] <= 1e-12
        assert report['numeric_arrays'][key]['changed_finite_count'] == 1024
        assert report['numeric_arrays'][key]['ranking_checked'] == (key == 'merits')
        if key == 'merits':
            assert report['numeric_arrays'][key]['stable_rank_equal']
            assert report['numeric_arrays'][key]['default_rank_equal']


@pytest.mark.parametrize('field', ['candidates', 'fingerprints', 'feasible'])
def test_resealed_non_numeric_identity_drift_is_refused(evidence, field):
    directory, screen, row, control, values = evidence
    if field == 'feasible':
        screen[field][0] = False
    else:
        screen[field][0, 0] += 1e-13
    row['initial_screen'] = reseal(directory, 'screen.npz', screen)
    with pytest.raises(ValueError, match='exact native'):
        matched(directory, row, control, values)


def test_resealed_selected_parameter_drift_is_refused(evidence):
    directory, screen, row, control, values = evidence
    points = screen['candidates'][:16].copy()
    points[0, 0] += 1e-13
    row['selected_starts'] = reseal(directory, 'starts.npz', {'candidates': points})
    with pytest.raises(ValueError, match='selected starts'):
        matched(directory, row, control, values)


@pytest.mark.parametrize('field', ['losses', 'merits'])
def test_resealed_numeric_shape_dtype_and_excessive_drift_refused(evidence, field):
    directory, screen, row, control, values = evidence
    for change, message in ((lambda x: x.astype(np.float32), 'shape or dtype'),
                            (lambda x: x[:-1], 'shape or dtype'),
                            (lambda x: x + 1e-10, 'absolute difference')):
        original = screen[field].copy()
        screen[field] = change(original)
        row['initial_screen'] = reseal(directory, 'screen.npz', screen)
        with pytest.raises(ValueError, match=message):
            matched(directory, row, control, values)
        screen[field] = original


@pytest.mark.parametrize('new', [np.nan, np.inf, -np.inf])
def test_resealed_nonfinite_mask_change_refused(evidence, new):
    directory, screen, row, control, values = evidence
    screen['losses'][0] = new
    row['initial_screen'] = reseal(directory, 'screen.npz', screen)
    with pytest.raises(ValueError, match='nonfinite category'):
        matched(directory, row, control, values)


def test_identical_nonfinite_categories_allowed_without_fabricating_finite_values():
    reference = np.array([np.nan, np.inf, -np.inf, .1, .2])
    actual = reference.copy()
    actual[3] += 1e-13
    report = compare_values(actual, reference, 'losses')
    assert report['finite_count'] == 2
    assert report['nan_count'] == report['positive_infinity_count'] == report['negative_infinity_count'] == 1
    actual[1] = -np.inf
    with pytest.raises(ValueError, match='nonfinite category'):
        compare_values(actual, reference, 'losses')


def test_tolerance_never_allows_changed_stable_or_default_ranking():
    reference = np.array([0., 1e-14, 2.])
    with pytest.raises(ValueError, match='ranking differs'):
        compare_values(np.array([1e-13, 1e-14, 2.]), reference, 'merits')


def test_full_rank_guard_applies_beyond_selected_prefix():
    reference = np.arange(1024, dtype=float)
    reference[1023] = reference[1022] + 1e-13
    actual = reference.copy()
    actual[1022] += 5e-13
    with pytest.raises(ValueError, match='ranking differs'):
        compare_values(actual, reference, 'merits')


def test_actual_scalar_bytes_are_checked_even_when_manifest_is_not_resealed(evidence):
    directory, screen, row, control, values = evidence
    screen['losses'] += 1e-13
    reseal(directory, 'screen.npz', screen)
    with pytest.raises(ValueError, match='identity differs'):
        matched(directory, row, control, values)


def test_numeric_control_asset_must_match_native_scalar_hash(evidence):
    directory, screen, row, control, values = evidence
    np.savez(values, losses_423=screen['losses'] + 1e-13, merits_423=screen['merits'],
             losses_424=screen['losses'], merits_424=screen['merits'])
    with pytest.raises(ValueError, match='reference hash differs'):
        matched(directory, row, control, values)


@pytest.mark.parametrize('field', ['identity', 'fork', 'method', 'keys'])
def test_no_relaxation_of_identity_fork_scope_or_keys(evidence, field):
    directory, screen, row, control, values = evidence
    if field == 'identity': row['identity']['base_hash'] = 'different'
    elif field == 'fork': row['initialization_source']['parent_native']['fork_sha256'] = 'different'
    elif field == 'method': row['method'] = 'BASIN'
    else: del row['initial_screen']['arrays']['fingerprints']
    with pytest.raises(ValueError):
        matched(directory, row, control, values)


def test_worker_wrapper_restores_original_guard_and_retains_diagnostic(evidence, monkeypatch):
    from lab.architecture_repair import worker
    from lab.architecture_search import worker as original
    directory, _, row, control, values = evidence
    root = directory / 'root'
    arm = root / 'arms/0'
    arm.mkdir(parents=True)
    original_guard = original.matched
    report = matched(directory, row, control, values)
    monkeypatch.setattr(worker, 'matched', lambda *_: report)
    def simulated_worker(root_arg, index):
        assert Path(root_arg) == root and index == 0
        original.matched(row, control)
        assert json.loads((arm / DIAGNOSTIC).read_text()) == report
        assert row['initialization_numerical_diagnostic']['file'] == DIAGNOSTIC
        raise RuntimeError('science failed later')
    monkeypatch.setattr(original, 'run', simulated_worker)
    with pytest.raises(RuntimeError, match='science failed later'):
        worker.run(root, 0)
    assert original.matched is original_guard


def test_validation_wrapper_leaves_endpoint_delegate_and_restores_guard(evidence, monkeypatch):
    from lab.architecture_repair import validation
    from lab.architecture_search import validate as original
    directory, _, row, control, values = evidence
    report = matched(directory, row, control, values)
    (directory / DIAGNOSTIC).write_text(json.dumps(report))
    original_guard = original.matched
    monkeypatch.setattr(validation, 'matched', lambda *_: report)
    def endpoint(directory_arg, source, index, controls):
        assert directory_arg == directory and source == 'new-source' and index == 0
        original.matched(row, controls['423'])
        raise ValueError('endpoint reconstruction differs')
    monkeypatch.setattr(original, 'validated', endpoint)
    with pytest.raises(ValueError, match='endpoint reconstruction differs'):
        validation.validated(directory, 'new-source', 0, {'423': control})
    assert original.matched is original_guard


def test_loss_ranking_is_not_a_selection_guard():
    reference = np.array([0., 1e-14, 2.])
    report = compare_values(np.array([1e-13, 1e-14, 2.]), reference, 'losses')
    assert report['ranking_checked'] is False
    assert report['stable_rank_equal'] is None
    assert report['default_rank_equal'] is None

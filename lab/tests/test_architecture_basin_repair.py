"""Future BASIN423-only wrappers preserve optimizer and strict structural guards."""
import copy
import json

import numpy as np
import pytest

from lab.architecture_basin_repair import coordinator, validation, worker
from lab.public_reference.screen_audit import retain


@pytest.fixture
def evidence(tmp_path):
    candidates = np.arange(3072, dtype=float).reshape(1024, 3)
    screen = dict(candidates=candidates, losses=np.arange(1024, dtype=float),
                  merits=np.arange(1024, dtype=float), feasible=np.ones(1024, dtype=bool),
                  fingerprints=candidates / 100.)
    initial = retain(tmp_path / 'screen.npz', screen)
    starts = retain(tmp_path / 'starts.npz', {'candidates': candidates[:16]})
    control = dict(identity={'base_hash': 'base', 'topology_seed': 423},
                   algorithm_source={'fork_sha256': 'native'},
                   initial_screen=initial, selected_starts=starts)
    row = dict(assignment={'index': 3, 'topology_seed': 423}, method='BASIN',
               identity=copy.deepcopy(control['identity']),
               initialization_source={'parent_native': copy.deepcopy(control['algorithm_source'])},
               initial_screen=copy.deepcopy(initial), selected_starts=copy.deepcopy(starts))
    values = tmp_path / 'values.npz'
    np.savez(values, losses_423=screen['losses'], merits_423=screen['merits'],
             losses_424=screen['losses'], merits_424=screen['merits'])
    return tmp_path, screen, row, control, values


def reseal(directory, screen, row):
    (directory / 'screen.npz').unlink()
    row['initial_screen'] = retain(directory / 'screen.npz', screen)


def test_tiny_basin_scalar_drift_accepted_with_exact_structure(evidence):
    directory, screen, row, control, values = evidence
    screen['losses'][0] += 1e-13
    screen['merits'][0] += 1e-13
    reseal(directory, screen, row)
    report = validation.matched(directory, row, control, values)
    assert report['method'] == 'BASIN' and report['index'] == 3
    assert report['absolute_tolerance'] == 1e-12 and report['relative_tolerance'] == 0
    assert report['numeric_arrays']['merits']['stable_rank_equal']
    assert report['numeric_arrays']['merits']['default_rank_equal']
    assert report['numeric_arrays']['losses']['ranking_checked'] is False
    assert report['exact_selected_starts'] and report['exact_other_screen_arrays']


@pytest.mark.parametrize('field,value', [('index', 0), ('index', 1), ('index', 2),
                                        ('method', 'QN'), ('topology_seed', 424)])
def test_guard_rejects_every_other_policy_arm(evidence, field, value):
    directory, _, row, control, values = evidence
    if field == 'method': row[field] = value
    else: row['assignment'][field] = value
    with pytest.raises(ValueError, match='restricted'):
        validation.matched(directory, row, control, values)


@pytest.mark.parametrize('field', ['candidates', 'fingerprints', 'feasible', 'merits'])
def test_resealed_structural_or_large_numeric_drift_refused(evidence, field):
    directory, screen, row, control, values = evidence
    if field == 'feasible': screen[field][0] = False
    elif field == 'merits': screen[field][0] += 1e-9
    else: screen[field][0, 0] += 1e-13
    reseal(directory, screen, row)
    with pytest.raises(ValueError):
        validation.matched(directory, row, control, values)


def test_worker_scopes_guard_and_writes_diagnostic_before_delegate_finishes(evidence, monkeypatch):
    from lab.architecture_search import worker as original
    directory, _, row, control, values = evidence
    report = validation.matched(directory, row, control, values)
    root = directory / 'root'
    arm = root / 'arms/3'
    arm.mkdir(parents=True)
    previous = original.matched
    monkeypatch.setattr(worker, 'matched', lambda *_: report)
    sentinel = object()
    def unchanged_worker(root_arg, index):
        assert root_arg == root and index == 3
        original.matched(row, control)
        assert json.loads((arm / validation.DIAGNOSTIC).read_text()) == report
        assert row['initialization_numerical_diagnostic']['file'] == validation.DIAGNOSTIC
        return sentinel
    monkeypatch.setattr(original, 'run', unchanged_worker)
    assert worker.run(root, 3) is sentinel
    assert original.matched is previous


def test_validator_still_delegates_basin_mechanism_and_endpoint_checks(evidence, monkeypatch):
    from lab.architecture_search import validate as original
    directory, _, row, control, values = evidence
    report = validation.matched(directory, row, control, values)
    (directory / validation.DIAGNOSTIC).write_text(json.dumps(report))
    previous = original.matched
    monkeypatch.setattr(validation, 'matched', lambda *_: report)
    def unchanged_endpoint(directory_arg, source, index, controls):
        assert directory_arg == directory and source == 'future-source' and index == 3
        original.matched(row, controls['423'])
        raise ValueError('basin cohort replay failed')
    monkeypatch.setattr(original, 'validated', unchanged_endpoint)
    with pytest.raises(ValueError, match='basin cohort replay failed'):
        validation.validated(directory, 'future-source', 3, {'423': control})
    assert original.matched is previous


@pytest.mark.parametrize('index', [0, 1, 2, 4, True, 3.0])
def test_wrappers_reject_other_indices_before_any_execution(tmp_path, index):
    with pytest.raises(ValueError, match='restricted'):
        worker.run(tmp_path, index)
    with pytest.raises(ValueError, match='restricted'):
        coordinator.run(tmp_path, index)
    with pytest.raises(ValueError, match='restricted'):
        validation.validated(tmp_path, 'source', index, {})

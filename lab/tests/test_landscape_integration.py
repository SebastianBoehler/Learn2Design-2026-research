"""All four policies bind their real runner, initialization and replay contracts."""
import copy
import json
import pytest

from lab.tests.test_architecture_repair_validation import evidence, reseal
from lab.landscape_search import initialization
from lab.landscape_search.protocol import assignment


@pytest.mark.parametrize('index', range(4))
@pytest.mark.parametrize('failure', [False, True])
def test_worker_binds_selected_solver_and_restores_every_hook(tmp_path, monkeypatch, index, failure):
    from lab.landscape_search import worker, relax, exchange
    from lab.architecture_search import worker as old, basin_portfolio
    original = (old.assignment, old.matched, basin_portfolio.run)
    case = assignment(index)
    chosen = relax if case['method'] == 'RELAX' else exchange
    solver = lambda *args: case['method']
    monkeypatch.setattr(chosen, 'run', solver)
    monkeypatch.setattr(worker, 'matched', lambda *args: {'status': 'passed'})
    arm = tmp_path / 'arms' / str(index)
    arm.mkdir(parents=True)
    def delegate(root, received):
        assert root == tmp_path and received == index
        assert old.assignment(index) == case
        assert basin_portfolio.run is solver
        row = {}
        old.matched(row, {})
        assert json.loads((arm / initialization.DIAGNOSTIC).read_text()) == {'status': 'passed'}
        assert row['initialization_numerical_diagnostic']['file'] == initialization.DIAGNOSTIC
        if failure:
            raise ValueError('intentional downstream failure')
        return case
    monkeypatch.setattr(old, 'run', delegate)
    if failure:
        with pytest.raises(ValueError, match='downstream'):
            worker.run(tmp_path, index)
    else:
        assert worker.run(tmp_path, index) == case
    assert (old.assignment, old.matched, basin_portfolio.run) == original


@pytest.mark.parametrize('index', range(4))
def test_validator_delegates_endpoint_failure_and_restores_hooks(tmp_path, monkeypatch, index):
    from lab.landscape_search import validate
    from lab.architecture_search import validate as old
    original = (old.assignment, old.matched, old.mechanism)
    seen = []
    monkeypatch.setattr(validate, 'check_retained', lambda *args: seen.append(args))
    monkeypatch.setattr(validate, 'mechanism', lambda *args: {'checked': True})
    def delegate(directory, source, received, controls):
        assert old.assignment(index) == assignment(index)
        old.matched({'case': index}, {})
        assert old.mechanism(directory, {}) == {'checked': True}
        raise ValueError('endpoint mismatch')
    monkeypatch.setattr(old, 'validated', delegate)
    with pytest.raises(ValueError, match='endpoint mismatch'):
        validate.validated(tmp_path, 'source', index, {})
    assert len(seen) == 1
    assert (old.assignment, old.matched, old.mechanism) == original


@pytest.mark.parametrize('index', range(4))
def test_native_numeric_guard_for_every_new_assignment(evidence, monkeypatch, index):
    directory, screen, row, control, values = evidence
    monkeypatch.setattr(initialization, 'VALUES', values)
    row['assignment'] = assignment(index)
    row['method'] = row['assignment']['method']
    screen['losses'] += 1e-15
    screen['merits'] += 1e-15
    row['initial_screen'] = reseal(directory, 'screen.npz', screen)
    assert initialization.matched(directory, row, control)['status'] == 'passed'
    for mutation in ('large_loss', 'parameters', 'assignment'):
        changed = copy.deepcopy(row)
        data = copy.deepcopy(screen)
        if mutation == 'large_loss': data['losses'][0] += 1e-10
        elif mutation == 'parameters': data['candidates'][0, 0] += 1e-10
        else: changed['assignment']['optimizer_seed'] += 1
        changed['initial_screen'] = reseal(directory, 'screen.npz', data)
        with pytest.raises(ValueError):
            initialization.matched(directory, changed, control)

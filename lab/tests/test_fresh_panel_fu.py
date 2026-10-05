"""Exact fresh-case bindings, source forks, and finalization failure behavior."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.fresh_panel_fu import faithful_donor, fixed_u, portfolio, protocol, worker
from lab.fresh_panel_fu.result_persistence import save_result


ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / 'run_data/exp092/reference/rank4_compatible.py'
S_RAW = ROOT / 'run_data/fresh-panel/failed-raw-20260926/arms'


def test_eight_exact_assignments_match_retained_s_base_and_control():
    controls = json.loads(protocol.CONTROLS.read_text())['controls']
    bases = json.loads(protocol.BASES.read_text())['cases']
    for lane in range(4):
        for order, method in enumerate(('FIXED_U', 'FAITHFUL_DONOR')):
            index = 2 * lane + order
            case = protocol.assignment(index)
            assert case['method'] == method
            assert case['base_hash'] == bases[str(lane)]['base_hash']
            assert case['s_result_sha256'] == controls[str(2 * lane)]['result_sha256']
            assert case['s_loss'] == controls[str(2 * lane)]['loss']
            s = json.loads((S_RAW / str(2 * lane) / 'result.json').read_text())
            protocol.require_base(index, s['identity'])
            assert case['topology_seed'] == s['identity']['topology_seed']
            assert case['optimizer_seed'] == s['identity']['optimizer_seed']
            assert case['proposal_seed'] == s['identity']['proposal_seed']
            assert case['seconds'] == case['scored_target'] == 14_400
            assert worker.policy(method).__name__.endswith(
                'fixed_u' if order == 0 else 'faithful_donor')


@pytest.mark.parametrize('index', [-1, 8, True, 1.0])
def test_unregistered_index_fails(index):
    with pytest.raises(ValueError, match='unregistered'):
        protocol.assignment(index)


def test_exact_base_and_s_control_files_are_frozen(tmp_path, monkeypatch):
    original = protocol.assignment(0)
    wrong = dict(base_hash='0' * 64, topology_seed=original['topology_seed'],
                 optimizer_seed=original['optimizer_seed'], proposal_seed=original['proposal_seed'])
    with pytest.raises(ValueError, match='base differs'):
        protocol.require_base(0, wrong)
    changed = tmp_path / 'controls.json'
    changed.write_bytes(protocol.CONTROLS.read_bytes() + b' ')
    monkeypatch.setattr(protocol, 'CONTROLS', changed)
    with pytest.raises(ValueError, match='control file differs'):
        protocol.assignment(0)


def test_future_owned_fork_matches_retained_f_and_asset_location(tmp_path):
    parent = portfolio.source_text(ASSET.read_text())
    variant = portfolio.source_text(faithful_donor.modified_source(ASSET.read_text()))
    assert hashlib.sha256(variant.encode()).hexdigest() == (
        'f4b2a4b92afbe094f7ac1e15eab4a7a51ebab196af8cff749115ee1365c65760')
    assert hashlib.sha256(parent.encode()).hexdigest() != hashlib.sha256(variant.encode()).hexdigest()
    row = {}
    alg = faithful_donor.build(ASSET, tmp_path, row, protocol.assignment(1)['proposal_seed'])
    assert alg.module.__file__ == str(ASSET)
    assert row['algorithm_source']['fork_sha256'] == hashlib.sha256(variant.encode()).hexdigest()
    assert row['method_mechanism']['method'] == 'FAITHFUL_DONOR'


def test_zero_donor_births_are_valid_nonactivation(tmp_path, monkeypatch):
    row = {}
    faithful_donor.build(ASSET, tmp_path, row, protocol.assignment(1)['proposal_seed'])
    (tmp_path / 'curve.json').write_text('[]')
    monkeypatch.setattr(portfolio, 'verify', lambda *args: {'valid': True})
    assert faithful_donor.verify(row, tmp_path) == dict(
        valid=True, faithful_tickets=0, faithful_activated=False)
    row['portfolio_audit']['events'].append(dict(kind='donor-restart'))
    with pytest.raises(ValueError, match='ticket count'):
        faithful_donor.verify(row, tmp_path)


def test_finalizer_retains_curve_when_telemetry_finish_fails(tmp_path):
    obj = SimpleNamespace(time_steps=[1.], loss_history=[np.array([0.5])],
                          is_feasible_history=[np.array([True])])
    class BrokenAudit:
        def finish(self):
            raise RuntimeError('telemetry failed')

    row = dict(source='a' * 64, assignment=protocol.assignment(1), allocation={})
    with pytest.raises(RuntimeError, match='telemetry failed'):
        worker.finish(tmp_path, row, obj, BrokenAudit())
    assert json.loads((tmp_path / 'curve.json').read_text())[0]['losses'] == [0.5]
    assert json.loads((tmp_path / 'result.json').read_text())['status'] == 'failed'


@pytest.mark.parametrize('index', range(8))
def test_exact_case_policy_build_without_scoring(index, tmp_path):
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe

    case = protocol.assignment(index)
    obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
                           case['proposal_seed'], protocol.SECONDS)
    protocol.require_base(index, base)
    row = {}
    alg = worker.policy(case['method']).build(ASSET, tmp_path, row,
                                              case['proposal_seed'])
    assert alg.module.__file__ == str(ASSET)
    assert row['algorithm_source']['fork_sha256'] == (
        fixed_u.FORK if case['method'] == 'FIXED_U' else
        'f4b2a4b92afbe094f7ac1e15eab4a7a51ebab196af8cff749115ee1365c65760')
    assert corpus_probe(obj, SimpleNamespace(module=alg.module)) == dict(
        corpus_overlap=False, canonical_coverage=True, objective_evaluations=0)
    assert obj.eval_count == 0


def test_nonfinite_final_result_retains_field_path_and_fails(tmp_path):
    row = dict(source='a' * 64, assignment=protocol.assignment(0),
               allocation=dict(job_id='1'), ended_at='2026-09-27T00:00:00Z',
               diagnostics=dict(predicted_gain=float('nan')), files={})
    with pytest.raises(ValueError):
        save_result(tmp_path, row)
    receipt = json.loads((tmp_path / 'serialization-failure.json').read_text())
    assert receipt['status'] == 'serialization_failed'
    assert receipt['nonfinite_paths'] == ['$.diagnostics.predicted_gain']
    assert not (tmp_path / 'result.json').exists()

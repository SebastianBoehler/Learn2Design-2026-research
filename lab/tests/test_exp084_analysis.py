"""Reject contaminated or incomplete basin evidence before interpreting a gate."""
import copy
import hashlib
import json
import pytest
from lab.analysis.exp084 import validate_campaign, validate_row
from lab.experiments.exp084 import protocol
from lab.campaigns.runtime_provenance import SCHEMA, EVALUATOR_PACKAGES, canonical_fingerprint


@pytest.fixture(autouse=True)
def synthetic_runtime(monkeypatch):
    evaluator = {'packages': {p: {} for p in EVALUATOR_PACKAGES},
                 'sources': {p: 'test-source' for p in EVALUATOR_PACKAGES}}
    monkeypatch.setattr(protocol, 'EXPECTED_EVALUATOR', canonical_fingerprint(evaluator))


def runtime():
    row = {'schema': SCHEMA, 'packages': {p: {} for p in EVALUATOR_PACKAGES},
           'evaluator_sources': {p: 'test-source' for p in EVALUATOR_PACKAGES},
           'evaluator_fingerprint': protocol.EXPECTED_EVALUATOR,
           'jax': {'default_backend': 'gpu', 'enable_x64': True,
                   'devices': [{'device_kind': protocol.GPU_KIND}]}}
    return row | {'runtime_fingerprint': canonical_fingerprint(row)}


def fixture(task, loss=1.):
    topology, optimizer, proposal, arm = task
    probe = {'status': 'success', 'experiment': protocol.EXPERIMENT, 'source': 'frozen',
             'runtime': runtime(), 'objective_evaluations': 0, 'identities': {str(t): {'base_hash': str(t)} for t in protocol.TOPOLOGIES}}
    row = probe | {'topology_seed': topology, 'optimizer_seed': optimizer,
        'proposal_seed': proposal, 'arm': arm, 'task_id': protocol.task_id(*task),
        'identity': probe['identities'][str(topology)], 'control_sha256': protocol.CONTROL_SHA256,
        'donor_sha256': protocol.DONOR_SHA256, 'budget_seconds': 3600, 'scored_seconds': 3600.1,
        'trace': [{'eval_count': 1, 'elapsed_seconds': 100., 'loss': loss,
                   'feasible': True, 'best_feasible_loss': loss}], 'best_feasible_loss': loss, 'details': None}
    return row, probe


@pytest.mark.parametrize('mutation', ['clock', 'incumbent', 'identity', 'partial', 'seed', 'runtime'])
def test_reject_corrupted_row(mutation):
    row, probe = fixture(protocol.tasks()[0])
    assert validate_row(row, probe, 'frozen')['best_feasible_loss'] == 1.
    row = copy.deepcopy(row)
    if mutation == 'clock':
        row['trace'][0]['elapsed_seconds'] = 3601
    elif mutation == 'incumbent':
        row['trace'][0]['best_feasible_loss'] = .5
    elif mutation == 'identity':
        row['identity']['base_hash'] = 'other'
    elif mutation == 'partial':
        row['scored_seconds'] = 3599
    elif mutation == 'runtime':
        row['runtime']['jax']['enable_x64'] = False
    else:
        row['optimizer_seed'] += 1
    with pytest.raises(ValueError):
        validate_row(row, probe, 'frozen')


def test_matrix_and_hash_validation(tmp_path):
    refs = []
    for task in protocol.tasks():
        row, probe = fixture(task, {'control': 2., 'random': 1., 'corpus': .5}[task[3]])
        if task[3] != 'control':
            loss = row['best_feasible_loss']
            row['trace'] = [row['trace'][0] | {'eval_count': i + 1, 'elapsed_seconds': 100. + i} for i in range(4)]
            chain = {'steps': 1, 'best_feasible_loss': loss, 'best_finite_loss': loss}
            row['details'] = {'screening': [chain.copy() for _ in range(4)],
                'final_chains': [chain.copy() for _ in range(4)],
                'selection': {'selection_basis': 'feasible_loss', 'selected_chain': 0,
                              'all_screened_chains_infeasible': False}}
        path = tmp_path / (row['task_id'] + '.json')
        path.write_text(json.dumps(row))
        refs.append({'task_id': row['task_id'], 'file': path.name,
                     'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
    summary = {'status': 'success', 'source': 'frozen', 'experiment': protocol.EXPERIMENT, 'rows': refs}
    result = validate_campaign(summary, tmp_path, probe, 'frozen')
    assert result['gates']['corpus']['consideration_gate']
    assert result['pairs'][0]['corpus_minus_random'] == -.5
    assert result['promotion_authorized'] is False
    with pytest.raises(ValueError, match='matrix'):
        validate_campaign(summary | {'rows': refs[:-1]}, tmp_path, probe, 'frozen')
    with pytest.raises(ValueError, match='matrix'):
        validate_campaign(summary | {'rows': refs[:-1] + [refs[0]]}, tmp_path, probe, 'frozen')
    path.write_text('{}')
    with pytest.raises(ValueError, match='hash'):
        validate_campaign(summary, tmp_path, probe, 'frozen')

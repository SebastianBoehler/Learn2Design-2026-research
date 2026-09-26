"""Campaign identity, retained quota evidence and honest comparator denominators."""
import hashlib
import json
import numpy as np
import pytest

from lab.quota_dev import protocol, validate
from lab.next_search import policy
from lab.tests.test_next_search_policy import builders, Objective


def write_json(path, value):
    path.write_text(json.dumps(value))


def seal(directory, row):
    row['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in directory.iterdir() if p.name not in ('result.json', 'validated.json')}
    write_json(directory/'result.json', row)
    write_json(directory/'validated.json', dict(source=row['source'], assignment=row['assignment'],
        result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))


@pytest.fixture
def completed(tmp_path, builders, monkeypatch):
    monkeypatch.setattr(validate, 'runtime_gate', lambda runtime: None)
    row, obj = {}, Objective()
    algorithm = policy.build(None, 'Q', tmp_path, row, 201105)
    pool, merit, fp = algorithm._screen_once(obj)
    keep = algorithm.inner._quota_admission(obj, pool, merit, fp)
    obj.time_elapsed = 14_399.
    algorithm._chunked_vg_aux(obj, pool[keep])
    trace = [dict(seconds=t, losses=loss.tolist(), feasible=flag.tolist())
             for t, loss, flag in zip(obj.time_steps, obj.loss_history, obj.is_feasible_history, strict=True)]
    row.update(source='test-source', assignment=protocol.assignment(0), method='Q',
        identity=dict(base_hash=protocol.CASES[0][3]), runtime={}, horizon='full14400',
        reused_development_case=True, status='success', entry_eval_count=0,
        loss=min(v for event in trace for v in event['losses']), eval_count=obj.eval_count,
        scored_seconds=14_400.1, phase_log=[], public_bounds=obj.bounds.tolist())
    write_json(tmp_path/'curve.json', trace)
    write_json(tmp_path/'scored-start.json', dict(source=row['source'], assignment=row['assignment'], entry_eval_count=0))
    seal(tmp_path, row)
    return tmp_path, row


def test_exact_development_assignments_and_no_reserved_cases():
    expected = [(423, 200105, 201105), (425, 200107, 201107), (426, 200108, 201108)]
    for index, (topology, optimizer, proposal) in enumerate(expected):
        assert protocol.assignment(index) == dict(index=index, method='Q', topology_seed=topology,
            optimizer_seed=optimizer, proposal_seed=proposal, seconds=14_400)
    for index in (-1, 3, True, '0'):
        with pytest.raises(ValueError):
            protocol.assignment(index)


def test_full_q_evidence_validates(completed):
    directory, row = completed
    assert validate.validated(directory, row['source'], 0)['loss'] == row['loss']


@pytest.mark.parametrize('change', ['base', 'short', 'seed', 'receipt'])
def test_rejects_wrong_base_horizon_seed_or_receipt(completed, change):
    directory, row = completed
    if change == 'base':
        row['identity']['base_hash'] = 'wrong'
    elif change == 'short':
        row['scored_seconds'] = 1200.
    elif change == 'seed':
        row['assignment']['proposal_seed'] += 1
    seal(directory, row)
    if change == 'receipt':
        write_json(directory/'validated.json', {})
    with pytest.raises(ValueError):
        validate.validated(directory, row['source'], 0)


def test_rejects_quota_tampering_even_with_resealed_artifact(completed):
    from lab.public_reference.screen_audit import retain
    directory, row = completed
    p = directory/row['quota_selection']['file']
    with np.load(p) as data:
        changed = {name: data[name].copy() for name in data.files}
    changed['selected_indices'][0] = changed['selected_indices'][1]
    p.unlink()
    row['quota_selection'] = retain(p, changed)
    seal(directory, row)
    with pytest.raises(AssertionError):
        validate.validated(directory, row['source'], 0)


def test_post_deadline_loss_cannot_replace_endpoint(completed):
    directory, row = completed
    trace = json.loads((directory/'curve.json').read_text())
    trace.append(dict(seconds=14_400.05, losses=[-999.], feasible=[True]))
    row['eval_count'] += 1
    write_json(directory/'curve.json', trace)
    seal(directory, row)
    assert validate.validated(directory, row['source'], 0)['loss'] == row['loss']
    row['loss'] = -999.
    seal(directory, row)
    with pytest.raises(ValueError, match='endpoint'):
        validate.validated(directory, row['source'], 0)


def test_comparison_keeps_missing_submission_case_out_of_mean():
    rows = [dict(assignment=protocol.assignment(i), method='Q', status='success',
                 horizon='full14400', identity=dict(base_hash=protocol.CASES[i][3]),
                 scored_seconds=14_400., loss=float(i)) for i in range(3)]
    report = protocol.compare(rows)
    assert report['promotion_authorized'] is False
    assert report['comparisons']['U']['count'] == report['comparisons']['N']['count'] == 3
    submission = report['comparisons']['S']
    assert submission['count'] == 2
    assert [item['topology_seed'] for item in submission['effects']] == [425, 426]
    assert submission['mean_delta'] == sum(item['delta'] for item in submission['effects'])/2
    with pytest.raises(ValueError, match='incomplete'):
        protocol.compare(rows[:2])


def test_bad_assignment_fails_before_dependency_setup(monkeypatch, tmp_path):
    from lab.quota_dev.worker import run
    from lab.architecture_search import bootstrap
    def forbidden(root):
        pytest.fail('invalid assignment reached dependency setup')
    monkeypatch.setattr(bootstrap, 'prepare', forbidden)
    with pytest.raises(ValueError, match='unregistered'):
        run(tmp_path, 3)


def test_base_guard_accepts_only_registered_identity():
    for index, case in enumerate(protocol.CASES):
        protocol.require_base(index, dict(base_hash=case[3]))
        with pytest.raises(ValueError, match='base differs'):
            protocol.require_base(index, dict(base_hash=protocol.CASES[(index+1)%3][3]))

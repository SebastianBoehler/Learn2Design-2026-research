"""Finite approved schedule, identity-checked dependencies and isolated accounting."""
import hashlib
import json
from pathlib import Path
import pytest
from lab.architecture_search import deploy
from lab.architecture_search.plan import prepare, smoke_parent, smoke_plan
from lab.architecture_search.protocol import assignment
from lab.reset_age.transport import dependent_plan
from lab.proposal_followup.deploy import prior


REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')


def identity(job, name):
    return dict(job_id=str(job), cluster='galvani', user='gfh527', account='gehler',
                job_name=name, source_sha256='a'*64, script_sha256='b'*64)


def test_both_new_lanes_start_independently_with_temporary_third_predecessor():
    predecessor = identity(2904809, 'existing')
    dispatched = {i: identity(4000+i, f'lane-{i}') for i in range(4)}
    parents = [smoke_parent(i, predecessor, dispatched) for i in range(4)]
    assert parents == [None, dispatched[0], None, dispatched[2]]
    assert [assignment(i)['method'] for i in range(4)] == ['QN', 'QN', 'BASIN', 'BASIN']
    assert [assignment(i)['topology_seed'] for i in range(4)] == [423, 424, 424, 423]
    # Two new independent chains:0->1 and2->3; existing U420 is not a dependency.
    for invalid in (-1, 4, True):
        with pytest.raises(ValueError):
            smoke_parent(invalid, predecessor, dispatched)


def test_science_scripts_have_full_budget_and_no_deadline(tmp_path):
    for index in range(4):
        local = tmp_path/str(index)
        spec = prepare(local, REMOTE, f'test-{index}', 'a'*64, '/runtime/python', index)
        spec = dependent_plan(local, spec, prior(identity(100+index, f'smoke-{index}')))
        script = (local/'job.sbatch').read_bytes()
        assert spec.time_limit == '04:35:00' and spec.gpus == 1
        assert spec.cpus == 4 and spec.memory == '32G'
        assert b'--deadline' not in script
        assert b'--kill-on-invalid-dep=yes' in script
        assert f'--index {index}'.encode() in script and b'--lane ' not in script
        assert f'--dependency=afterok:{100+index}'.encode() in script
        assert b'lab.architecture_search.coordinator' in script
        assert hashlib.sha256(script).hexdigest() == spec.script_sha256
        assert spec.result_path == REMOTE/f'lane-{index}/result.json'


def test_smokes_bound_runtime_without_global_deadline(tmp_path):
    spec = smoke_plan(tmp_path/'smoke', task_id='smoke-test', submission_nonce='smoke-test',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=REMOTE/'smoke-0', remote_root=REMOTE/'repo',
        remote_python='/usr/bin/python3', source_sha256='a'*64)
    assert spec.time_limit == '00:05:00' and spec.gpus == 1
    assert spec.controller_timeout_seconds == 86400
    assert b'--deadline' not in (tmp_path/'smoke/job.sbatch').read_bytes()
    assert deploy.ESTIMATED_GPU_HOURS == pytest.approx(18 + 40/60)


def test_reservation_is_idempotent_and_preserves_unrelated_entries(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    (tmp_path/'run_data/round2').mkdir(parents=True)
    (tmp_path/'lab').mkdir()
    unrelated = dict(experiment='older', source='z'*64, allocation_limit_gpu_hours=17.3,
                     arbitrary_data={'do_not_touch': [1, 2]})
    path = tmp_path/'lab/round2_usage.json'
    path.write_text(json.dumps(dict(active_allocations=[unrelated], actual_gpu_hours=12.)))
    row = dict(source='a'*64, remote_root=str(REMOTE), jobs={'lane-0': '4000'})
    deploy.reserve(row)
    first = json.loads(path.read_text())
    deploy.reserve(row)
    assert json.loads(path.read_text()) == first
    assert first['active_allocations'][0] == unrelated and first['actual_gpu_hours'] == 12.
    reservation = first['active_allocations'][1]
    assert reservation['estimated_allocation_gpu_hours'] == pytest.approx(18+40/60)
    assert reservation['maximum_combined_concurrency'] == 3
    assert reservation['maximum_new_concurrency'] == 2
    assert not any('limit' in key or 'cap' in key for key in reservation)
    changed = dict(row, source='c'*64)
    with pytest.raises(ValueError, match='already reserved'):
        deploy.reserve(changed)
    assert json.loads(path.read_text()) == first


def predecessor_fixture(tmp_path, monkeypatch, state='RUNNING', exit_code='0:0'):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    path = tmp_path/'run_data/fixed-existing'
    path.mkdir(parents=True)
    receipt = dict(source=deploy.PREDECESSOR_SOURCE, remote_root=str(REMOTE),
                   jobs={'science': deploy.PREDECESSOR_JOB})
    (path/'deployment.json').write_text(json.dumps(receipt))
    ident = identity(deploy.PREDECESSOR_JOB, 'u420')
    ident['source_sha256'] = deploy.PREDECESSOR_SOURCE
    row = [deploy.PREDECESSOR_JOB, 'galvani', 'gfh527', 'gehler', 'u420', state,
           exit_code, '123', 'cpu=4,gres/gpu=1']
    value = dict(identity=ident, accounting='|'.join(row)+'|\n')
    monkeypatch.setattr(deploy, 'ssh', lambda command: json.dumps(value).encode())
    local = tmp_path/'prepared'
    local.mkdir()
    return local, value


@pytest.mark.parametrize('state', ['RUNNING', 'COMPLETED'])
def test_predecessor_accepts_exact_running_or_completed_success(tmp_path, monkeypatch, state):
    local, value = predecessor_fixture(tmp_path, monkeypatch, state)
    assert deploy.predecessor(local) == value['identity']
    assert (local/'predecessor.json').exists()


@pytest.mark.parametrize('state,code', [('FAILED', '1:0'), ('COMPLETED', '1:0'), ('PENDING', '0:0')])
def test_predecessor_rejects_failed_or_unstarted_state(tmp_path, monkeypatch, state, code):
    local, _ = predecessor_fixture(tmp_path, monkeypatch, state, code)
    with pytest.raises(ValueError, match='not running or successfully complete'):
        deploy.predecessor(local)
    assert not (local/'predecessor.json').exists()


def test_predecessor_rejects_accounting_owner_mismatch(tmp_path, monkeypatch):
    local, value = predecessor_fixture(tmp_path, monkeypatch)
    value['accounting'] = value['accounting'].replace('|gehler|', '|other|')
    with pytest.raises(ValueError, match='accounting identity'):
        deploy.predecessor(local)


def test_interrupted_dependency_preparation_cannot_submit_as_independent(tmp_path):
    target = tmp_path/'control'
    spec = prepare(target, REMOTE, 'test-0', 'a'*64, '/runtime/python', 0)
    parent = identity(100, 'smoke-0')
    with pytest.raises(ValueError, match='prepared prerequisite'):
        deploy.validate_plan(target, spec, 'a'*64, parent)
    spec = dependent_plan(target, spec, prior(parent))
    deploy.validate_plan(target, spec, 'a'*64, parent)
    with pytest.raises(ValueError, match='unexpected prepared dependency'):
        deploy.validate_plan(target, spec, 'a'*64, None)
    with pytest.raises(ValueError, match='source or script'):
        deploy.validate_plan(target, spec, 'c'*64, parent)

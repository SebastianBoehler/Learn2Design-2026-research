"""Repair has one finite QN lane and cannot overlap a live original QN arm."""
import json
from pathlib import Path
import hashlib
import pytest
from lab.architecture_repair import deploy
from lab.architecture_repair.protocol import assignment, ORIGINAL_JOBS, ORIGINAL_SOURCE
from lab.architecture_repair.plan import prepare, smoke_plan, smoke_parent
from lab.proposal_followup.deploy import prior
from lab.reset_age.transport import dependent_plan

REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/repair-test')


def identity(job, name):
    return dict(job_id=job, job_name=name, cluster='galvani', user='gfh527', account='gehler',
                source_sha256=ORIGINAL_SOURCE, script_sha256='b'*64)


def test_only_two_serial_qn_arms_and_no_extra_basin():
    assert [(assignment(i)['method'], assignment(i)['topology_seed']) for i in range(2)] == [('QN', 423), ('QN', 424)]
    parent = identity('4000', 'new-qn423')
    assert smoke_parent(0, {}) is None
    assert smoke_parent(1, {0: parent}) == parent
    for index in (2, 3, -1, True):
        with pytest.raises(ValueError):
            assignment(index)
    assert deploy.ESTIMATED_GPU_HOURS == pytest.approx(9+20/60)


def test_repair_scripts_point_to_repair_and_all_fail_invalid_dependencies(tmp_path):
    for index in range(2):
        target = tmp_path/f'smoke-{index}'
        smoke = smoke_plan(target, task_id=f'smoke-{index}', submission_nonce=f'smoke-{index}',
            cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
            remote_campaign=REMOTE/f'smoke-{index}', remote_root=REMOTE/'repo',
            remote_python='/usr/bin/python3', source_sha256='a'*64)
        assert smoke.time_limit == '00:05:00'
        script = (target/'job.sbatch').read_bytes()
        assert b'--kill-on-invalid-dep=yes' in script
        assert hashlib.sha256(script).hexdigest() == smoke.script_sha256
        target = tmp_path/f'lane-{index}'
        science = prepare(target, REMOTE, f'qn-{index}', 'a'*64, '/python', index)
        science = dependent_plan(target, science, prior(identity(str(100+index), f'smoke-{index}')))
        script = (target/'job.sbatch').read_bytes()
        assert b'lab.architecture_repair.coordinator' in script
        assert f'--index {index}'.encode() in script
        assert b'--deadline' not in script and b'--kill-on-invalid-dep=yes' in script
        assert science.time_limit == '04:35:00' and science.gpus == 1
        assert hashlib.sha256(script).hexdigest() == science.script_sha256


def original_state(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    location = tmp_path/'run_data/architecture-search'
    location.mkdir(parents=True)
    (location/'deployment.json').write_text(json.dumps(dict(source=ORIGINAL_SOURCE,
        remote_root=str(REMOTE), jobs=ORIGINAL_JOBS)))
    records = {name: dict(identity=identity(job, name), prerequisite=None, control='')
               for name, job in ORIGINAL_JOBS.items()}
    records['smoke-1']['prerequisite'] = prior(records['lane-0']['identity'])
    records['lane-1']['prerequisite'] = prior(records['smoke-1']['identity'])
    records['smoke-1']['control'] = 'JobState=PENDING Dependency=afterok:2905012(failed) Reason=DependencyNeverSatisfied'
    records['lane-1']['control'] = 'JobState=PENDING Dependency=afterok:2905013(unfulfilled) Reason=Dependency'
    rows = {}
    for name, job in ORIGINAL_JOBS.items():
        rows[name] = [job, 'galvani', 'gfh527', 'gehler', name,
                      'FAILED' if name == 'lane-0' else 'PENDING', '1:0' if name == 'lane-0' else '0:0',
                      '123' if name == 'lane-0' else '0', 'cpu=4,gres/gpu=1']
    def read(command):
        return json.dumps(dict(records=records, accounting='\n'.join('|'.join(r)+'|' for r in rows.values()))).encode()
    monkeypatch.setattr(deploy, 'ssh', read)
    local = tmp_path/'prepared'
    local.mkdir()
    return local, records, rows


def test_terminal_failed_original_and_exact_blocked_chain_admit_repair(tmp_path, monkeypatch):
    local, records, _ = original_state(tmp_path, monkeypatch)
    result = deploy.predecessor(local)
    assert result['records'] == records
    assert (local/'original-qn-state.json').exists()


@pytest.mark.parametrize('name,state', [('lane-0', 'RUNNING'), ('lane-0', 'COMPLETED'),
                                        ('lane-1', 'RUNNING'), ('lane-1', 'COMPLETED'),
                                        ('smoke-1', 'RUNNING')])
def test_any_possible_live_or_completed_original_qn_blocks_repair(tmp_path, monkeypatch, name, state):
    local, _, rows = original_state(tmp_path, monkeypatch)
    rows[name][5] = state
    with pytest.raises(ValueError):
        deploy.predecessor(local)


@pytest.mark.parametrize('dependency', ['(null)', 'afterany:2905012', 'afterok:2905012(failed)?afterany:9999'])
def test_pending_chain_without_exclusive_failed_dependency_blocks_repair(tmp_path, monkeypatch, dependency):
    local, records, _ = original_state(tmp_path, monkeypatch)
    records['smoke-1']['control'] = 'JobState=PENDING Dependency='+dependency
    with pytest.raises(ValueError, match='not blocked'):
        deploy.predecessor(local)


def test_repair_reservation_does_not_mutate_original_campaign(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    (tmp_path/'run_data/round2').mkdir(parents=True)
    (tmp_path/'lab').mkdir()
    old = dict(experiment='ARCHITECTURE-SEARCH-001', source=ORIGINAL_SOURCE,
               jobs={'lane-0': '2905012'}, estimated_allocation_gpu_hours=18+40/60)
    path = tmp_path/'lab/round2_usage.json'
    path.write_text(json.dumps(dict(active_allocations=[old], actual_gpu_hours=123.)))
    row = dict(source='a'*64, remote_root=str(REMOTE), jobs={})
    deploy.reserve(row)
    value = json.loads(path.read_text())
    assert value['active_allocations'][0] == old and value['actual_gpu_hours'] == 123.
    new = value['active_allocations'][1]
    assert new['experiment'] == 'ARCHITECTURE-SEARCH-001R-QN' and new['science_arms'] == 2
    assert new['maximum_new_concurrency'] == 1 and new['maximum_combined_concurrency'] == 3
    deploy.reserve(row)
    assert json.loads(path.read_text()) == value

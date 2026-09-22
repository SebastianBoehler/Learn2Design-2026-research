"""Prepared BASIN423 replacement cannot run beside its original queued arm."""
import hashlib
import json
from pathlib import Path
import pytest
from lab.architecture_basin_repair import deploy
from lab.architecture_basin_repair.protocol import assignment, ORIGINAL_SOURCE, ORIGINAL_JOBS
from lab.architecture_basin_repair.plan import prepare, smoke_parent, smoke_plan
from lab.proposal_followup.deploy import prior
from lab.reset_age.transport import dependent_plan

REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/basin-repair-test')


def identity(job, name):
    return dict(job_id=job, job_name=name, cluster='galvani', user='gfh527', account='gehler',
                source_sha256=ORIGINAL_SOURCE, script_sha256='b'*64)


def test_only_existing_basin423_and_original424_dependency():
    assert (assignment(3)['method'], assignment(3)['topology_seed'], assignment(3)['seconds']) == ('BASIN', 423, 14400)
    parent = identity('2905016', 'original-basin424')
    assert smoke_parent(3, parent) == parent
    for index in (-1, 0, 1, 2, 4, True):
        with pytest.raises(ValueError):
            assignment(index)
    assert deploy.ESTIMATED_GPU_HOURS == pytest.approx(4+40/60)


def test_repair_smoke_then_science_scripts_keep_original_dependency(tmp_path):
    target = tmp_path/'smoke-3'
    parent = identity('2905016', 'original-basin424')
    smoke = smoke_plan(target, task_id='smoke-3', submission_nonce='smoke-3',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=REMOTE/'smoke-3', remote_root=REMOTE/'repo',
        remote_python='/usr/bin/python3', source_sha256='a'*64)
    smoke = dependent_plan(target, smoke, prior(parent))
    script = (target/'job.sbatch').read_bytes()
    assert b'--dependency=afterok:2905016' in script and b'--kill-on-invalid-dep=yes' in script
    assert smoke.time_limit == '00:05:00'
    assert hashlib.sha256(script).hexdigest() == smoke.script_sha256
    target = tmp_path/'lane-3'
    science = prepare(target, REMOTE, 'basin-3', 'a'*64, '/python', 3)
    science = dependent_plan(target, science, prior(identity('4000', 'new-smoke-3')))
    script = (target/'job.sbatch').read_bytes()
    assert b'lab.architecture_basin_repair.coordinator' in script and b'--index 3' in script
    assert b'--dependency=afterok:4000' in script and b'--deadline' not in script
    assert science.time_limit == '04:35:00' and science.gpus == 1
    assert hashlib.sha256(script).hexdigest() == science.script_sha256


def original_state(tmp_path, monkeypatch, state='RUNNING'):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    location = tmp_path/'run_data/architecture-search'
    location.mkdir(parents=True)
    (location/'deployment.json').write_text(json.dumps(dict(source=ORIGINAL_SOURCE,
        remote_root=str(REMOTE), jobs=ORIGINAL_JOBS)))
    records = {name: dict(identity=identity(job, name)) for name, job in ORIGINAL_JOBS.items()}
    rows = {name: [job, 'galvani', 'gfh527', 'gehler', name,
                  state if name == 'lane-2' else 'CANCELLED', '0:0',
                  '123' if name == 'lane-2' else '0', 'cpu=4,gres/gpu=1']
            for name, job in ORIGINAL_JOBS.items()}
    def read(command):
        assert 'scancel' not in command and 'sbatch' not in command.replace('job.sbatch', '')
        assert "arms/3/scored-start.json" in command
        return json.dumps(dict(records=records, accounting='\n'.join('|'.join(r)+'|' for r in rows.values()))).encode()
    monkeypatch.setattr(deploy, 'ssh', read)
    local = tmp_path/'prepared'
    local.mkdir()
    return local, records, rows


@pytest.mark.parametrize('state', ['RUNNING', 'COMPLETED'])
def test_exact_old_cancellations_and_healthy_parent_admit_preflight(tmp_path, monkeypatch, state):
    local, records, _ = original_state(tmp_path, monkeypatch, state)
    assert deploy.predecessor(local) == records['lane-2']['identity']
    assert (local/'original-basin-state.json').exists()


@pytest.mark.parametrize('name,state,elapsed', [('smoke-3', 'PENDING', '0'), ('lane-3', 'PENDING', '0'),
    ('lane-3', 'RUNNING', '1'), ('lane-3', 'COMPLETED', '100'), ('lane-3', 'CANCELLED', '10')])
def test_original_not_cancelled_while_unstarted_blocks_replacement(tmp_path, monkeypatch, name, state, elapsed):
    local, _, rows = original_state(tmp_path, monkeypatch)
    rows[name][5], rows[name][7] = state, elapsed
    with pytest.raises(ValueError, match='first be cancelled'):
        deploy.predecessor(local)


def test_failed_parent_cannot_release_replacement(tmp_path, monkeypatch):
    local, _, rows = original_state(tmp_path, monkeypatch, 'FAILED')
    with pytest.raises(ValueError, match='BASIN424'):
        deploy.predecessor(local)
    rows['lane-2'][5:7] = ['COMPLETED', '1:0']
    with pytest.raises(ValueError, match='BASIN424'):
        deploy.predecessor(local)


def test_new_reservation_preserves_original_and_qn_repair(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    (tmp_path/'run_data/round2').mkdir(parents=True)
    (tmp_path/'lab').mkdir()
    old = [dict(experiment='ARCHITECTURE-SEARCH-001', source=ORIGINAL_SOURCE),
           dict(experiment='ARCHITECTURE-SEARCH-001R-QN', source='q'*64)]
    path = tmp_path/'lab/round2_usage.json'
    path.write_text(json.dumps(dict(active_allocations=old, actual_gpu_hours=123.)))
    row = dict(source='a'*64, remote_root=str(REMOTE), jobs={})
    deploy.reserve(row)
    value = json.loads(path.read_text())
    assert value['active_allocations'][:2] == old and value['actual_gpu_hours'] == 123.
    replacement = value['active_allocations'][2]
    assert replacement['experiment'] == 'ARCHITECTURE-SEARCH-001R-BASIN'
    assert replacement['science_arms'] == 1 and replacement['maximum_new_concurrency'] == 1
    deploy.reserve(row)
    assert json.loads(path.read_text()) == value

"""Finite approved schedule, identity-checked dependencies and isolated accounting."""
import hashlib
import json
from pathlib import Path
import pytest
from lab.landscape_search import deploy
from lab.landscape_search.plan import prepare, smoke_parent, smoke_plan
from lab.landscape_search.protocol import assignment
from lab.reset_age.transport import dependent_plan
from lab.proposal_followup.deploy import prior


REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')


def identity(job, name):
    return dict(job_id=str(job), cluster='galvani', user='gfh527', account='gehler',
                job_name=name, source_sha256='a'*64, script_sha256='b'*64)


def test_two_independent_lanes_have_only_within_lane_dependencies():
    dispatched = {i: identity(4000+i, f'lane-{i}') for i in range(4)}
    parents = [smoke_parent(i, dispatched) for i in range(4)]
    assert parents == [None, dispatched[0], None, dispatched[2]]
    assert [assignment(i)['method'] for i in range(4)] == ['RELAX', 'RELAX', 'EXCHANGE', 'EXCHANGE']
    assert [assignment(i)['topology_seed'] for i in range(4)] == [423, 424, 424, 423]
    assert deploy.DISPATCH_ORDER == (0, 2, 1, 3)
    for invalid in (-1, 4, True):
        with pytest.raises(ValueError):
            smoke_parent(invalid, dispatched)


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
        assert b'lab.landscape_search.coordinator' in script
        assert hashlib.sha256(script).hexdigest() == spec.script_sha256
        assert spec.result_path == REMOTE/f'lane-{index}/result.json'


def test_smokes_bound_runtime_without_global_deadline(tmp_path):
    spec = smoke_plan(tmp_path/'smoke', task_id='smoke-test', submission_nonce='smoke-test',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=REMOTE/'smoke-0', remote_root=REMOTE/'repo',
        remote_python='/usr/bin/python3', source_sha256='a'*64)
    assert spec.time_limit == '00:05:00' and spec.gpus == 1
    assert spec.controller_timeout_seconds == 86400
    assert b'--kill-on-invalid-dep=yes' in (tmp_path/'smoke/job.sbatch').read_bytes()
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
    assert reservation['maximum_combined_concurrency'] == 2
    assert reservation['maximum_new_concurrency'] == 2
    assert not any('limit' in key or 'cap' in key for key in reservation)
    changed = dict(row, source='c'*64)
    with pytest.raises(ValueError, match='already reserved'):
        deploy.reserve(changed)
    assert json.loads(path.read_text()) == first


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


def test_frozen_preparation_rejects_source_archive_and_pointer_drift(tmp_path, monkeypatch):
    from lab.probe_allocation.identity import digest_manifest
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    source = tmp_path/'module.py'
    source.write_text('exact bytes')
    local = tmp_path/'prepared'
    local.mkdir()
    manifest = {'module.py': hashlib.sha256(source.read_bytes()).hexdigest()}
    (local/'manifest.json').write_text(json.dumps(manifest))
    (local/'source.tar.gz').write_bytes(b'archive')
    prep = dict(source=digest_manifest(manifest), local_root=str(local),
                archive_sha256=hashlib.sha256(b'archive').hexdigest())
    (local/'preparation.json').write_text(json.dumps(prep))
    deploy.validate_preparation(local, prep)
    source.write_text('changed source')
    with pytest.raises(ValueError, match='source drift'):
        deploy.validate_preparation(local, prep)
    source.write_text('exact bytes')
    (local/'source.tar.gz').write_bytes(b'changed archive')
    with pytest.raises(ValueError, match='archive fingerprint'):
        deploy.validate_preparation(local, prep)
    with pytest.raises(ValueError, match='frozen receipt'):
        deploy.validate_preparation(local, dict(prep, source='c'*64))


def test_authorization_has_exact_schedule_and_cluster_scope(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'RUN', tmp_path)
    row = dict(experiment='LANDSCAPE-SEARCH-002', science_arms=4, topologies=[423, 424],
        seconds=14400, maximum_concurrency=2, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', no_automatic_expansion=True, no_heartbeat=True)
    path = tmp_path/'authorization.json'
    path.write_text(json.dumps(row))
    assert deploy.authorized() == row
    for key, value in [('maximum_concurrency', 3), ('science_arms', 5), ('user', 'wrong')]:
        path.write_text(json.dumps(dict(row, **{key: value})))
        with pytest.raises(ValueError, match='authorization'):
            deploy.authorized()


def test_panel_requires_exact_registered_assignments():
    from lab.landscape_search.protocol import comparison
    rows = [dict(assignment=assignment(i), loss=.1) for i in range(4)]
    controls = {str(i): dict(loss=.2) for i in (423, 424)}
    assert comparison(rows, controls)['promotion_authorized'] is False
    rows[0]['assignment'] = dict(rows[0]['assignment'], method='EXCHANGE')
    with pytest.raises(ValueError, match='result identity'):
        comparison(rows, controls)


def test_dispatch_orders_two_independent_chains_with_exact_smoke_parents(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    monkeypatch.setattr(deploy, 'RUN', tmp_path/'run')
    run = tmp_path/'run'
    run.mkdir()
    local = run/'prepared'
    local.mkdir()
    prep = dict(local_root=str(local), source='a'*64)
    (run/'preparation.json').write_text(json.dumps(prep))
    (local/'tests.json').write_text(json.dumps(dict(exit_code=0)))
    (local/'uploaded.json').write_text('{}')
    runtime_dir = tmp_path/'lab/correlated_proposals'
    runtime_dir.mkdir(parents=True)
    (runtime_dir/'runtime.json').write_text(json.dumps(dict(python='/runtime/python', versions={'jax': '1'})))
    row = dict(local_root=str(local), source='a'*64, name='landscape-test', remote_root=str(REMOTE), jobs={})
    (run/'deployment.json').write_text(json.dumps(row))
    monkeypatch.setattr(deploy, 'authorized', lambda: {'test': 'exact scoped authorization'})
    monkeypatch.setattr(deploy, 'validate_preparation', lambda *a: None)
    monkeypatch.setattr(deploy, 'preflight', lambda *a: None)
    monkeypatch.setattr(deploy, 'reserve', lambda *a: None)
    monkeypatch.setattr(deploy, 'ssh', lambda *a: b'{"jax":"1"}')
    launched = []

    def launch(local_arm, remote, spec):
        script = (local_arm/'control/job.sbatch').read_text()
        dependency = [line for line in script.splitlines() if line.startswith('#SBATCH --dependency=')]
        job = str(1000+len(launched))
        launched.append((spec.campaign_dir.name, dependency))
        return dict(identity(job, spec.job_name), source_sha256=spec.source_sha256,
                    script_sha256=spec.script_sha256)

    monkeypatch.setattr(deploy, 'launch_exact', launch)
    deploy.deploy()
    assert launched == [
        ('smoke-0', []), ('lane-0', ['#SBATCH --dependency=afterok:1000']),
        ('smoke-2', []), ('lane-2', ['#SBATCH --dependency=afterok:1002']),
        ('smoke-1', ['#SBATCH --dependency=afterok:1001']),
        ('lane-1', ['#SBATCH --dependency=afterok:1004']),
        ('smoke-3', ['#SBATCH --dependency=afterok:1003']),
        ('lane-3', ['#SBATCH --dependency=afterok:1006'])]
    assert len(json.loads((local/'dispatched.json').read_text())['jobs']) == 8


def test_plan_rejects_wrong_owner_or_expanded_allocation(tmp_path):
    from dataclasses import replace
    spec = prepare(tmp_path/'control', REMOTE, 'test-0', 'a'*64, '/runtime/python', 0)
    for update in (dict(account='other'), dict(gpus=2), dict(time_limit='08:35:00')):
        with pytest.raises(ValueError, match='allocation'):
            deploy.validate_plan(tmp_path/'control', replace(spec, **update), 'a'*64, None)


def test_coordinator_binds_registered_control_interface():
    from lab.landscape_search import coordinator
    from lab.architecture_search.initialization import controls
    assert coordinator.controls is controls

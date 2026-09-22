"""Third-lane scope, source isolation, controller reuse and exact dependencies."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import pytest
from lab.maturation_search import deploy
from lab.maturation_search.protocol import assignment, comparison, EXPERIMENT, PREDECESSOR_JOBS, PREDECESSOR_SOURCE
from lab.maturation_search.plan import prepare, smoke_parent, smoke_plan
from lab.reset_age.transport import dependent_plan
from lab.proposal_followup.deploy import prior

REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/maturation-test')


def identity(job, name):
    return dict(job_id=str(job), cluster='galvani', user='gfh527', account='gehler',
                job_name=name, source_sha256='a'*64, script_sha256='b'*64)


def predecessors():
    return {i: dict(identity(job, f'old-{i}'), source_sha256=PREDECESSOR_SOURCE)
            for i, job in enumerate(PREDECESSOR_JOBS)}


def test_exact_two_separately_dependent_lanes():
    parents = predecessors()
    assert smoke_parent(0, parents) == parents[0]
    assert smoke_parent(1, parents) == parents[1]
    with pytest.raises(ValueError, match='predecessor'):
        smoke_parent(0, {0: parents[1]})
    assert deploy.DISPATCH_ORDER == (0, 1)
    assert [assignment(i)['method'] for i in range(2)] == ['MATURE', 'MATURE']
    assert [assignment(i)['topology_seed'] for i in range(2)] == [423, 424]
    assert all(assignment(i)['seconds'] == 14400 for i in range(2))
    for index in (-1, 2, True):
        with pytest.raises(ValueError):
            assignment(index)


def test_science_and_smoke_resources_and_dependencies(tmp_path):
    for index in range(2):
        target = tmp_path/str(index)
        spec = prepare(target, REMOTE, f'maturation-{index}', 'a'*64, '/runtime/python', index)
        parent = identity(100+index, f'smoke-{index}')
        with pytest.raises(ValueError, match='prerequisite'):
            deploy.validate_plan(target, spec, 'a'*64, parent)
        spec = dependent_plan(target, spec, prior(parent))
        deploy.validate_plan(target, spec, 'a'*64, parent)
        script = (target/'job.sbatch').read_bytes()
        assert spec.experiment == EXPERIMENT and spec.time_limit == '04:35:00'
        assert (spec.gpus, spec.cpus, spec.memory) == (1, 4, '32G')
        assert b'lab.maturation_search.coordinator' in script
        assert b'--kill-on-invalid-dep=yes' in script and b'--deadline' not in script
        assert hashlib.sha256(script).hexdigest() == spec.script_sha256
        for update in (dict(account='other'), dict(gpus=2), dict(time_limit='08:35:00')):
            with pytest.raises(ValueError, match='allocation'):
                deploy.validate_plan(target, replace(spec, **update), 'a'*64, parent)
    smoke = smoke_plan(tmp_path/'smoke', task_id='maturation-smoke', submission_nonce='maturation-smoke',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=REMOTE/'smoke-0', remote_root=REMOTE/'repo',
        remote_python='/usr/bin/python3', source_sha256='a'*64)
    assert smoke.time_limit == '00:05:00' and smoke.controller_timeout_seconds == 86400
    assert b'--kill-on-invalid-dep=yes' in (tmp_path/'smoke/job.sbatch').read_bytes()


def test_authorization_and_reservation_do_not_expand_old_schedule(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    monkeypatch.setattr(deploy, 'RUN', tmp_path/'run_data/maturation-search')
    deploy.RUN.mkdir(parents=True)
    (tmp_path/'run_data/round2').mkdir()
    (tmp_path/'lab').mkdir()
    row = dict(experiment=EXPERIMENT, science_arms=2, topologies=[423, 424], seconds=14400,
        maximum_concurrency=2, maximum_combined_concurrency=3,
        ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527',
        account='gehler', partition='a100-galvani', qos='normal',
        no_automatic_expansion=True, no_heartbeat=True,
        predecessor_jobs=list(PREDECESSOR_JOBS), predecessor_source=PREDECESSOR_SOURCE)
    auth = deploy.RUN/'authorization.json'
    auth.write_text(json.dumps(row))
    assert deploy.authorized() == row
    auth.write_text(json.dumps(dict(row, maximum_concurrency=3)))
    with pytest.raises(ValueError, match='authorization'):
        deploy.authorized()
    older = dict(experiment='LANDSCAPE-SEARCH-002', source='b'*64, jobs={'lane-0': '123'}, marker='unchanged')
    usage = tmp_path/'lab/round2_usage.json'
    usage.write_text(json.dumps(dict(entries=[{'keep': 1}], active_allocations=[older])))
    request = dict(source='a'*64, remote_root=str(REMOTE), jobs={'lane-0': '456'})
    deploy.reserve(request)
    first = json.loads(usage.read_text())
    deploy.reserve(request)
    assert json.loads(usage.read_text()) == first
    assert first['entries'] == [{'keep': 1}] and first['active_allocations'][0] == older
    new = first['active_allocations'][1]
    assert (new['science_arms'], new['maximum_new_concurrency'], new['maximum_combined_concurrency']) == (2, 2, 3)
    assert new['estimated_allocation_gpu_hours'] == pytest.approx(9+20/60)
    with pytest.raises(ValueError, match='already reserved'):
        deploy.reserve(dict(request, source='c'*64))


def test_reused_dispatch_launches_only_four_jobs_and_restores_bindings(tmp_path, monkeypatch):
    monkeypatch.setattr(deploy, 'ROOT', tmp_path)
    monkeypatch.setattr(deploy, 'RUN', tmp_path/'run')
    run = deploy.RUN
    run.mkdir()
    local = run/'prepared'
    local.mkdir()
    (run/'preparation.json').write_text(json.dumps(dict(local_root=str(local), source='a'*64)))
    (local/'tests.json').write_text('{"exit_code":0}')
    (local/'uploaded.json').write_text('{}')
    runtime_dir = tmp_path/'lab/correlated_proposals'
    runtime_dir.mkdir(parents=True)
    (runtime_dir/'runtime.json').write_text(json.dumps(dict(python='/runtime/python', versions={'jax': '1'})))
    row = dict(local_root=str(local), source='a'*64, name='maturation-test', remote_root=str(REMOTE), jobs={})
    (run/'deployment.json').write_text(json.dumps(row))
    monkeypatch.setattr(deploy, 'authorized', lambda: {'test': 'authorization'})
    monkeypatch.setattr(deploy, 'reserve', lambda *a: None)
    monkeypatch.setattr(deploy, 'verify_predecessors', lambda local: predecessors())
    shared = deploy.shared
    monkeypatch.setattr(shared, 'validate_preparation', lambda *a: None)
    monkeypatch.setattr(shared, 'preflight', lambda *a: None)
    monkeypatch.setattr(shared, 'ssh', lambda *a: b'{"jax":"1"}')
    before = (shared.ROOT, shared.RUN, shared.EXPERIMENT, shared.DISPATCH_ORDER, shared.prepare)
    launched = []

    def launch(local_arm, remote, spec):
        lines = (local_arm/'control/job.sbatch').read_text().splitlines()
        dependency = [line for line in lines if line.startswith('#SBATCH --dependency=')]
        job = str(1000+len(launched))
        launched.append((spec.campaign_dir.name, dependency, spec.experiment))
        return dict(identity(job, spec.job_name), source_sha256=spec.source_sha256,
                    script_sha256=spec.script_sha256)

    monkeypatch.setattr(shared, 'launch_exact', launch)
    deploy.deploy()
    assert launched == [('smoke-0', ['#SBATCH --dependency=afterok:2906320'], 'INFRA-SMOKE-001'),
        ('lane-0', ['#SBATCH --dependency=afterok:1000'], EXPERIMENT),
        ('smoke-1', ['#SBATCH --dependency=afterok:2906325'], 'INFRA-SMOKE-001'),
        ('lane-1', ['#SBATCH --dependency=afterok:1002'], EXPERIMENT)]
    assert (shared.ROOT, shared.RUN, shared.EXPERIMENT, shared.DISPATCH_ORDER, shared.prepare) == before
    assert len(json.loads((local/'dispatched.json').read_text())['jobs']) == 4


def test_comparison_requires_two_complete_registered_arms():
    rows = [dict(assignment=assignment(i), loss=.1) for i in range(2)]
    controls = {str(i): dict(loss=.2) for i in (423, 424)}
    assert comparison(rows, controls)['methods']['MATURE']['supports_fresh_panel']
    with pytest.raises(ValueError, match='incomplete'):
        comparison(rows[:1], controls)
    rows[1]['assignment'] = dict(rows[1]['assignment'], method='RELAX')
    with pytest.raises(ValueError, match='result identity'):
        comparison(rows, controls)


def test_controller_hook_restoration_after_failure(monkeypatch):
    shared = deploy.shared
    before = (shared.RUN, shared.EXPERIMENT, shared.DISPATCH_ORDER)
    def failed():
        assert shared.EXPERIMENT == EXPERIMENT and shared.DISPATCH_ORDER == (0, 1)
        raise RuntimeError('test failure before submission')
    monkeypatch.setattr(shared, 'deploy', failed)
    with pytest.raises(RuntimeError, match='before submission'):
        deploy.deploy()
    assert (shared.RUN, shared.EXPERIMENT, shared.DISPATCH_ORDER) == before

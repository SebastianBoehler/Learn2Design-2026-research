"""Offline execution controls and retained evidence, without contacting Slurm."""
import json
from pathlib import Path
import shutil
from datetime import timedelta

import pytest

from lab.deadline_panel import launch, start_guard

PROPOSED = Path('run_data/deadline-panel/proposed-20260928-1000')


def write(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row))


@pytest.fixture
def prepared(tmp_path):
    for name in ('proposal.json', 'plan.json'):
        shutil.copy(PROPOSED / name, tmp_path / name)
    for key in ('infra-smoke', 'mechanics-0', 'arm-0'):
        (tmp_path / key).mkdir()
        for name in ('spec.json', 'job.sbatch', 'assignment.json'):
            path = PROPOSED / key / name
            if path.exists():
                shutil.copy(path, tmp_path / key / name)
    write(tmp_path / 'authorization.json', dict(authorized=True, source_sha256=launch.SOURCE,
          max_concurrent_gpus=3, max_allocation_gpu_seconds=252300))
    write(tmp_path / 'uploaded.json', dict(source_sha256=launch.SOURCE,
          remote_root=launch.read(tmp_path / 'proposal.json')['remote_root']))
    return tmp_path


def terminal(directory, spec, result):
    job = '12345'
    write(directory / spec.result_path.name, result)
    sha = launch.digest(directory / spec.result_path.name)
    identity = spec.identity(job)
    write(directory / 'identity.json', identity)
    write(directory / 'terminal.json', dict(identity, schema='learn2design.slurm-terminal.v1',
          state='COMPLETED', exit_code='0:0', elapsed='00:01:00', result_sha256=sha))
    write(directory / 'outcome.json', dict(identity, schema='learn2design.slurm-controller-outcome.v1',
          status='success', state='COMPLETED', exit_code='0:0', elapsed='00:01:00', result_sha256=sha))


def test_infra_retention_and_tamper(prepared):
    launch.guard(prepared, 'infra')
    spec = launch.spec_for(prepared, 'infra-smoke')
    directory = prepared / 'retained/infra-smoke'
    terminal(directory, spec, dict(status='success', job_id='12345', task_id=spec.task_id,
                                  gpu={'name': 'NVIDIA A100-PCIE-40GB'}))
    assert launch.validate_retained(prepared, 'infra-smoke', directory)['kind'] == 'infrastructure'
    (directory / 'result.json').write_text('{}')
    with pytest.raises(ValueError, match='fingerprint'):
        launch.validate_retained(prepared, 'infra-smoke', directory)


def test_authority_and_prior_stage_required(prepared):
    with pytest.raises(FileNotFoundError):
        launch.guard(prepared, 'mechanics-a')
    authority = launch.read(prepared / 'authorization.json')
    authority['max_concurrent_gpus'] = 4
    write(prepared / 'authorization.json', authority)
    with pytest.raises(ValueError, match='authorization'):
        launch.guard(prepared, 'infra')


def test_successful_receipt_is_idempotent_and_immutable(prepared, monkeypatch):
    directory = prepared / 'retained/infra-smoke'
    directory.mkdir(parents=True)
    (directory / 'one').write_text('raw')
    row = dict(source_sha256=launch.SOURCE, status='validated', files=launch.hashes(directory))
    write(prepared / 'execution/infra-smoke.json', row)
    monkeypatch.setattr(launch, 'client_for', lambda *a: pytest.fail('must not contact remote'))
    assert launch.run_one(prepared, {}, 'infra-smoke') == row
    (directory / 'one').write_text('changed')
    with pytest.raises(ValueError, match='bytes changed'):
        launch.run_one(prepared, {}, 'infra-smoke')


def test_science_controls_require_exact_registered_guard(prepared):
    with pytest.raises(FileNotFoundError):
        launch.spec_for(prepared, 'arm-0')
    original = (prepared / 'arm-0/job.sbatch').read_bytes()
    directory = start_guard.prepare(prepared, 'arm-0')
    assert start_guard.prepare(prepared, 'arm-0') == directory
    assert (prepared / 'arm-0/job.sbatch').read_bytes() == original
    assert launch.spec_for(prepared, 'arm-0').script_sha256 != launch.digest(prepared / 'arm-0/job.sbatch')
    with (directory / 'job.sbatch').open('a') as stream:
        stream.write('\ntrue\n')
    with pytest.raises(ValueError, match='sole registered'):
        launch.spec_for(prepared, 'arm-0')


def test_new_dispatch_after_deadline_rejected(prepared, monkeypatch):
    monkeypatch.setattr(launch, 'checked_receipt', lambda *a: {})
    with pytest.raises(ValueError, match='latest new science'):
        launch.guard(prepared, 'wave-1', now=start_guard.LATEST + timedelta(seconds=1))


def science(prepared, key):
    if key.startswith('arm-'):
        start_guard.prepare(prepared, key)
    case = launch.read(prepared / key / 'assignment.json')
    context = next(r for r in launch.read(prepared / 'plan.json')['contexts'] if r['case'] == case['case'])
    directory = prepared / 'retained' / key
    trace = [dict(seconds=599, losses=[.2], feasible=[True]),
             dict(seconds=601, losses=[-.5], feasible=[True])]
    stop = case['stop_seconds']
    policy = {'status': 'as_declared', 'failures': []}
    write(directory / 'run/trace.json', {'trace': trace})
    write(directory / 'run/policy-execution.json', policy)
    (directory / 'run/source.zip').write_bytes(b'captured sources fixture')
    result = dict(parameters={'method': case['method'], 'stop_seconds': stop},
        identity={**{k: case[k] for k in ('topology_seed', 'optimizer_seed')}, 'base_hash': context['base_hash']},
        execution={'status': 'returned'}, evidence={'status': 'recorded'}, policy_execution=policy,
        budget_seconds=14400, scored_seconds=stop + 10,
        endpoint=launch.endpoint(trace, budget_seconds=14400),
        source={'sha256': launch.digest(directory / 'run/source.zip')})
    write(directory / 'run/result.json', result)
    write(directory / 'run/horizon.json', dict(nominal_seconds=14400, requested_stop_seconds=stop,
        actual_scored_seconds=stop + 10, kind='full' if stop == 14400 else 'mechanics_prefix',
        endpoint=launch.endpoint(trace, budget_seconds=stop)))
    write(directory / 'assignment.json', case)
    runtime = dict(packages={k: {'version': 'fixture'} for k in launch.EVALUATOR_PACKAGES},
        evaluator_sources={k: 'a' * 64 for k in launch.EVALUATOR_PACKAGES},
        jax=dict(default_backend='gpu', enable_x64=True, devices=[{'device_kind': 'NVIDIA A100-PCIE-40GB'}]),
        cuda={'major': 13})
    runtime['evaluator_fingerprint'] = launch.canonical_fingerprint(dict(packages=runtime['packages'], sources=runtime['evaluator_sources']))
    runtime['runtime_fingerprint'] = launch.canonical_fingerprint(runtime)
    write(directory / 'runtime.json', runtime)
    seal(prepared, key, directory)
    return directory


def seal(prepared, key, directory):
    terminal(directory, launch.spec_for(prepared, key), dict(source_sha256=launch.SOURCE,
        job_id='12345', status='success', exit_code=0, timed_out=False,
        files={'run/' + name: value for name, value in launch.hashes(directory / 'run').items()}))


@pytest.mark.parametrize('key', ['mechanics-0', 'arm-0'])
def test_raw_horizon_and_context_base_identity(prepared, key):
    directory = science(prepared, key)
    detail = launch.validate_retained(prepared, key, directory)
    assert detail['kind'] == 'science'
    if key == 'mechanics-0':
        assert launch.read(directory / 'run/result.json')['endpoint'] != detail['endpoint']
    result = launch.read(directory / 'run/result.json')
    result['identity']['base_hash'] = 'b' * 64
    write(directory / 'run/result.json', result)
    seal(prepared, key, directory)
    with pytest.raises(ValueError, match='method/case/seed'):
        launch.validate_retained(prepared, key, directory)


def test_policy_failure_preserves_raw_but_fails_qualification(prepared):
    directory = science(prepared, 'arm-0')
    result = launch.read(directory / 'run/result.json')
    result['policy_execution']['status'] = 'method_failed'
    write(directory / 'run/result.json', result)
    write(directory / 'run/policy-execution.json', result['policy_execution'])
    seal(prepared, 'arm-0', directory)
    with pytest.raises(ValueError, match='policy/horizon'):
        launch.validate_retained(prepared, 'arm-0', directory)


def test_cutoff_equality_and_intent_cannot_first_submit(prepared, monkeypatch):
    start_guard.prepare(prepared, 'arm-0')
    monkeypatch.setattr(launch, 'client_for', lambda *a: object())
    monkeypatch.setattr(launch, 'run_resilient_task', lambda *a, **kw: pytest.fail('must not submit'))
    with pytest.raises(ValueError, match='only exact existing'):
        launch.run_one(prepared, launch.read(prepared / 'proposal.json'), 'arm-0', now=start_guard.LATEST)
    assert not (prepared / 'execution/arm-0-task.json').exists()


def test_uncertain_controller_stays_partial_without_receipt(prepared, monkeypatch):
    from types import SimpleNamespace
    key = 'infra-smoke'
    partial = prepared / 'retained' / (key + '.partial')
    write(partial / 'terminal.json', {'state': 'COMPLETED'})
    write(partial / 'outcome.json', {'status': 'failed'})
    monkeypatch.setattr(launch.subprocess, 'run', lambda *a, **k: None)
    client = SimpleNamespace(resource_status=lambda: SimpleNamespace(value='running'))
    with pytest.raises(RuntimeError, match='explicit exact-job recovery'):
        launch.fetch(prepared, launch.read(prepared / 'proposal.json'), key, client)
    assert partial.exists() and not (prepared / 'retained' / key).exists()
    assert not (prepared / 'execution' / (key + '.json')).exists()


def test_cross_mechanics_screen_work_and_moment_state(prepared):
    for i, method in enumerate(('S', 'N', 'C', 'R', 'U')):
        row = {'screen_audit': {
            'selected_starts': {'arrays': {'candidates': {'shape': [16, 181], 'sha256': 'selected'}}},
            'screens': [{'arrays': {'candidates': {'shape': [1024, 181], 'sha256': 'screen'}}}]}}
        if method in ('C', 'R', 'U'):
            row['refinement'] = dict(method=method, evaluated_points=1536, steps=24 if method == 'R' else 36,
                candidates=64, before={'state': 'common'}, selected=list(range(32)), rung={'age': 12})
        write(prepared / 'retained' / f'mechanics-{i}' / 'run/mechanism.json', row)
    launch.mechanics_check(prepared)
    path = prepared / 'retained/mechanics-2/run/mechanism.json'
    row = launch.read(path)
    row['refinement']['rung']['age'] = 0
    write(path, row)
    with pytest.raises(ValueError, match='moment age'):
        launch.mechanics_check(prepared)


@pytest.mark.parametrize('seconds,blocked', [(-1, False), (0, True), (1, True)])
def test_batch_cutoff_persists_failure_at_boundary(prepared, monkeypatch, seconds, blocked):
    import datetime
    import sys
    from types import SimpleNamespace
    directory = start_guard.prepare(prepared, 'arm-0')
    script = (directory / 'job.sbatch').read_text()
    inline = script.split("<<'DEADLINE_START_GUARD'\n", 1)[1].split('\nDEADLINE_START_GUARD', 1)[0]
    class Clock(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return start_guard.LATEST + timedelta(seconds=seconds)
    monkeypatch.chdir(prepared)
    monkeypatch.setenv('SLURM_JOB_ID', '12345')
    with monkeypatch.context() as clock_patch:
        clock_patch.setitem(sys.modules, 'datetime', SimpleNamespace(datetime=Clock, timezone=datetime.timezone))
        if blocked:
            with pytest.raises(SystemExit) as caught:
                exec(compile(inline, '<actual batch guard>', 'exec'), {})
            assert caught.value.code == 78
        else:
            exec(compile(inline, '<actual batch guard>', 'exec'), {})
    assert (prepared / 'process.json').exists() == blocked
    if blocked:
        assert launch.read(prepared / 'process.json')['source_sha256'] == launch.SOURCE

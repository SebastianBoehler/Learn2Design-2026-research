"""Zero-Objective campaign identity, barrier and retained-selection checks."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from lab.next_wave import deploy, dependency, plan, preparation, protocol, transport

REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/next-wave-test')
SOURCE = 'a' * 64


def parent(i=1):
    return dict(job_id=str(3100000 + i), cluster='galvani', user='gfh527',
                account='gehler', job_name=f'next-wave-parent-{i}')


def smoke(target):
    return plan.smoke_plan(target, task_id='test-smoke', submission_nonce='test-smoke',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', remote_campaign=REMOTE / 'smoke', remote_root=REMOTE / 'repo',
        remote_python='/usr/bin/python3', source_sha256=SOURCE)


def test_exact_panel_seeds_bases_and_pilot_horizons():
    cases = [protocol.assignment(i) for i in range(6)]
    assert [(c['method'], c['topology_seed']) for c in cases] == [
        ('UPDATE_COOLING', 426), ('PORTFOLIO', 426), ('FIXED_U', 426),
        ('UPDATE_COOLING', 425), ('LOOKAHEAD', 425), ('ROUTING', 425)]
    for i, case in enumerate(cases):
        assert (case['wave'], case['lane']) == divmod(i, 3)
        seeds = (200108, 201108) if i < 3 else (200107, 201107)
        assert (case['optimizer_seed'], case['proposal_seed']) == seeds
        assert case['seconds'] == case['scored_target'] == 14400
        protocol.require_base(i, {'base_hash': protocol.CASES[case['topology_seed']][2]})
        with pytest.raises(ValueError, match='base'):
            protocol.require_base(i, {'base_hash': '0' * 64})
    for i in protocol.PILOTS:
        assert protocol.assignment(i, True)['scored_target'] == 2400
        assert protocol.assignment(i, True)['seconds'] == 14400
    for i, pilot in [(True, False), (-1, False), (6, False), (1, True), (0, 1)]:
        with pytest.raises(ValueError):
            protocol.assignment(i, pilot)


def test_retained_control_and_wheel_identities():
    preparation.controls()


def test_three_parent_barrier_is_exact_and_tamper_evident(tmp_path):
    target = tmp_path / 'control'
    spec = smoke(target)
    parents = tuple(parent(i) for i in range(3))
    spec = dependency.attach(target, spec, parents)
    deploy.validate_plan(target, spec, SOURCE, parents, 'smoke')
    batch = (target / 'job.sbatch').read_text()
    assert '#SBATCH --dependency=afterok:3100000:3100001:3100002' in batch
    assert spec.controller_timeout_seconds == 86400
    with pytest.raises(ValueError, match='receipt'):
        dependency.verify(target, spec, parents[::-1])
    with pytest.raises(ValueError, match='already'):
        dependency.attach(target, spec, parents)
    with pytest.raises(ValueError, match='resources'):
        deploy.validate_plan(target, replace(spec, controller_timeout_seconds=600),
                             SOURCE, parents, 'smoke')
    (target / 'job.sbatch').write_text(batch.replace('#SBATCH --kill-on-invalid-dep=yes\n', ''))
    changed = replace(spec, script_sha256=hashlib.sha256((target / 'job.sbatch').read_bytes()).hexdigest())
    with pytest.raises(ValueError, match='script'):
        deploy.validate_plan(target, changed, SOURCE, parents, 'smoke')


@pytest.mark.parametrize('parents', [(), (parent(), parent()),
    tuple(parent(i) for i in range(4)), ({**parent(), 'account': 'other'},),
    ({**parent(), 'job_id': '31;exit'},)])
def test_invalid_dependencies_fail_before_mutation(tmp_path, parents):
    target = tmp_path / 'control'
    spec = smoke(target)
    before = (target / 'job.sbatch').read_bytes()
    with pytest.raises(ValueError, match='identity'):
        dependency.attach(target, spec, parents)
    assert (target / 'job.sbatch').read_bytes() == before
    assert not (target / 'prerequisite.json').exists()


@pytest.mark.parametrize('index,pilot', [(0, True), (4, True), (5, True), (0, False), (5, False)])
def test_science_plans_bind_exact_task_and_resource_envelope(tmp_path, index, pilot):
    target = tmp_path / 'control'
    key = ('pilot' if pilot else 'arm') + f'-{index}'
    spec = plan.prepare(target, REMOTE, key, SOURCE, '/bin/python3', index, pilot)
    spec = dependency.attach(target, spec, (parent(),))
    deploy.bind_stage(spec, key, REMOTE / key)
    deploy.validate_plan(target, spec, SOURCE, (parent(),), 'pilot' if pilot else 'arm')
    assert (spec.gpus, spec.cpus, spec.memory) == (1, 4, '32G')
    batch = (target / 'job.sbatch').read_text()
    assert f'--index {index}' in batch and ('--pilot' in batch) == pilot
    assert 'JAX_ENABLE_COMPILATION_CACHE=false' in batch
    assert 'lab.next_wave.coordinator' in batch
    with pytest.raises(ValueError, match='stage'):
        deploy.bind_stage(spec, key, REMOTE / 'unrelated')


def test_transport_and_resumed_submit_require_the_complete_identity(tmp_path, monkeypatch):
    spec = plan.prepare(tmp_path / 'control', REMOTE, 'arm-0', SOURCE, '/bin/python3', 0)
    good = spec.identity('3100000')
    transport.verify_identity(good, spec)
    for change in ({'partition': 'other'}, {'cpus': 8}, {'job_id': '12_3'},
                   {'result_path': '/tmp/unrelated'}, {'task_id': 'other'}):
        bad = {**good, **change}
        with pytest.raises(ValueError, match='identity'):
            transport.verify_identity(bad, spec)
    (tmp_path / 'identity.json').write_text(json.dumps({**good, 'gpus': 2}))
    monkeypatch.setattr(deploy, 'dispatch', lambda *a: pytest.fail('must not resubmit'))
    with pytest.raises(ValueError, match='identity'):
        deploy.submit(tmp_path, REMOTE, spec)


def test_deployment_constructs_eighteen_jobs_with_full_wave_barriers(tmp_path, monkeypatch):
    root, run, local = tmp_path / 'repo', tmp_path / 'run', tmp_path / 'prepared'
    for path in (root / 'lab/correlated_proposals', run, local):
        path.mkdir(parents=True)
    (root / 'lab/correlated_proposals/runtime.json').write_text(json.dumps(
        {'python': '/bin/python3', 'versions': {'numpy': 'test'}}))
    (run / 'preparation.json').write_text(json.dumps({'local_root': str(local), 'source': SOURCE}))
    (local / 'tests.json').write_text('{"exit_code":0}')
    (local / 'preflight.json').write_text('{}')
    monkeypatch.setattr(deploy, 'ROOT', root)
    monkeypatch.setattr(deploy, 'RUN', run)
    monkeypatch.setattr(deploy, 'authorized', lambda: {'test': True})
    monkeypatch.setattr(deploy, 'validate_preparation', lambda *args: None)
    monkeypatch.setattr(deploy, 'reserve', lambda *args: None)
    monkeypatch.setattr(deploy, 'upload', lambda *args: None)
    monkeypatch.setattr(deploy, 'ssh', lambda *args: b'{"numpy":"test"}')
    submitted = {}
    def submit(target, remote, spec):
        identity = spec.identity(str(3100000 + len(submitted)))
        prerequisite = target / 'control/prerequisite.json'
        parents = json.loads(prerequisite.read_text())['parents'] if prerequisite.exists() else []
        submitted[target.name] = (identity, parents)
        return identity
    monkeypatch.setattr(deploy, 'submit', submit)
    row = deploy.deploy()
    assert len(row['jobs']) == len(submitted) == 18
    for i in protocol.PILOTS:
        assert submitted[f'pilot-smoke-{i}'][1] == []
        assert submitted[f'pilot-{i}'][1] == [dependency.parent(submitted[f'pilot-smoke-{i}'][0])]
    gate0 = [dependency.parent(submitted[f'pilot-{i}'][0]) for i in protocol.PILOTS]
    gate1 = [dependency.parent(submitted[f'arm-{i}'][0]) for i in range(3)]
    for i in range(6):
        assert submitted[f'arm-smoke-{i}'][1] == (gate0 if i < 3 else gate1)
        assert submitted[f'arm-{i}'][1] == [dependency.parent(submitted[f'arm-smoke-{i}'][0])]


def test_fixed_u_retained_handoff_requires_actual_maxmin_starts(tmp_path):
    from lab.next_wave import fixed_u
    from lab.public_reference.screen_audit import retain
    rng = np.random.default_rng(72)
    initial = dict(candidates=rng.normal(size=(1024, 3)), merits=np.arange(1024.),
                   fingerprints=np.arange(1024))
    population = dict(candidates=rng.normal(size=(256, 32, 3)),
        merits=rng.uniform(-100, 1000, (256, 32)),
        fingerprints=np.arange(1024, 9216).reshape(256, 32),
        events=np.asarray([(g, island) for g in range(64) for island in range(4)]),
        centers=fixed_u.centers(initial['candidates'], initial['merits']))
    joint = {name: np.concatenate([initial[name], population[name].reshape((-1, *initial[name].shape[1:]))])
             for name in initial}
    keep = np.argsort(joint['merits'], kind='stable')[:1024]
    handoff = {name: value[keep] for name, value in joint.items()}
    indices = np.argsort(handoff['merits'])[:64]
    normalized = (handoff['candidates'][indices] + 10) / 20
    selected, distances = [0], np.linalg.norm(normalized - normalized[0], axis=1)
    while len(selected) < 16:
        chosen = int(np.argmax(distances))
        selected.append(chosen)
        distances = np.minimum(distances, np.linalg.norm(normalized - normalized[chosen], axis=1))
    starts = dict(candidates=handoff['candidates'][indices[selected]])
    row = dict(method_mechanism=dict(method='FIXED_U', proposal_generations=256,
        proposal_evaluations=8192, initializer='maxmin16_of_best64_handoff'),
        proposal=dict(generations=256, evaluations=8192), public_bounds=[[-10]*3, [10]*3])
    for key, arrays in [('initial_screen', initial), ('proposal_arrays', population),
                        ('handoff_pool', handoff), ('selected_starts', starts)]:
        row[key] = retain(tmp_path / f'{key}.npz', arrays)
    assert fixed_u.verify(row, tmp_path)['valid']
    row['selected_starts'] = retain(tmp_path / 'wrong.npz',
        {'candidates': handoff['candidates'][indices[:16]]})
    with pytest.raises(AssertionError):
        fixed_u.verify(row, tmp_path)

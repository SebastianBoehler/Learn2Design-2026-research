"""Zero-Objective checks for the nine-arm, three-lane follow-up controller."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from lab.followup_wave import deploy, dependency, plan, preparation, protocol, telemetry, transport

REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/followup-test')
SOURCE = 'a' * 64


def parent(i=0):
    return dict(job_id=str(3200000+i), cluster='galvani', user='gfh527',
                account='gehler', job_name=f'followup-parent-{i}')


def test_registered_panel_and_retained_controls():
    expected = [('POWER_REDISTRIBUTION', 425), ('NATIVE_N', 425), ('FIXED_U', 425),
                ('FAITHFUL_DONOR', 423), ('PORTFOLIO', 423), ('FIXED_U', 423),
                ('FAITHFUL_DONOR', 426), ('PORTFOLIO', 426), ('NATIVE_N', 426)]
    cases = [protocol.assignment(i) for i in range(9)]
    assert [(c['method'], c['topology_seed']) for c in cases] == expected
    assert [(c['wave'], c['lane']) for c in cases] == [divmod(i, 3) for i in range(9)]
    for case in cases:
        protocol.require_base(case['index'], {'base_hash': protocol.CASES[case['topology_seed']][2]})
        assert case['seconds'] == case['scored_target'] == 14400
    assert protocol.assignment(0, True)['scored_target'] == 2400
    for index, pilot in [(9, False), (1, True), (-1, False), (0, 1)]:
        with pytest.raises(ValueError):
            protocol.assignment(index, pilot)
    preparation.controls()


def test_pilot_score_excludes_post_horizon_observation():
    curve = [dict(seconds=2399., losses=[1.], feasible=[True]),
             dict(seconds=2401., losses=[0.], feasible=[True])]
    assert protocol.feasible_best(curve, protocol.PILOT_SECONDS) == 1.
    assert protocol.feasible_best(curve, protocol.SECONDS) == 0.


def test_portfolio_slot_times_track_both_objective_calls():
    obj = SimpleNamespace(time_steps=[14399., 14401.])
    np.testing.assert_array_equal(telemetry.scored_times(obj, 0, 16),
                                  [14399.]*8 + [14401.]*8)
    np.testing.assert_array_equal(telemetry.scored_times(obj, 0, 8),
                                  [14401.]*8 + [np.inf]*8)


def test_science_plan_and_dependency_identity(tmp_path):
    target = tmp_path / 'control'
    spec = plan.prepare(target, REMOTE, 'followup-test-arm-0', SOURCE,
                        '/bin/python3', 0)
    spec = dependency.attach(target, spec, (parent(),))
    deploy.validate_plan(target, spec, SOURCE, (parent(),), 'arm')
    batch = (target / 'job.sbatch').read_text()
    assert '#SBATCH --dependency=afterok:3200000' in batch
    assert '#SBATCH --no-requeue' in batch
    assert '#SBATCH --kill-on-invalid-dep=yes' in batch
    assert 'lab.followup_wave.coordinator' in batch
    assert (spec.gpus, spec.cpus, spec.memory, spec.time_limit) == (1, 4, '32G', '04:35:00')
    with pytest.raises(ValueError):
        deploy.validate_plan(target, replace(spec, source_sha256='b'*64), SOURCE,
                             (parent(),), 'arm')
    with pytest.raises(ValueError):
        dependency.verify(target, spec, (parent(1),))
    transport.verify_identity(spec.identity('3200010'), spec)


def test_exact_lane_serial_chain_has_no_cross_lane_dependency(tmp_path, monkeypatch):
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
    monkeypatch.setattr(deploy, 'ssh', lambda command: b'1.17.1' if 'scipy' in command
                        else b'{"numpy":"test"}')
    submitted = {}

    def fake_submit(target, remote, spec):
        ident = spec.identity(str(3200000 + len(submitted)))
        receipt = target / 'control/prerequisite.json'
        parents = json.loads(receipt.read_text())['parents'] if receipt.exists() else []
        submitted[target.name] = (ident, parents)
        return ident

    monkeypatch.setattr(deploy, 'submit', fake_submit)
    result = deploy.deploy()
    assert len(result['jobs']) == len(submitted) == 20
    assert submitted['pilot-smoke-0'][1] == []
    assert submitted['pilot-0'][1] == [dependency.parent(submitted['pilot-smoke-0'][0])]
    for lane in range(3):
        previous = submitted['pilot-0'][0] if lane == 0 else None
        for wave in range(3):
            index = 3*wave + lane
            smoke, arm = f'arm-smoke-{index}', f'arm-{index}'
            assert submitted[smoke][1] == ([dependency.parent(previous)] if previous else [])
            assert submitted[arm][1] == [dependency.parent(submitted[smoke][0])]
            previous = submitted[arm][0]

"""Infrastructure gates for the future-only four-lane F/U panel."""
import json
from pathlib import Path

import pytest

from lab.followup_wave.dependency import attach, verify as verify_afterok
from lab.fresh_panel_fu import deploy
from lab.fresh_panel_fu.plan import prepare as science_plan, smoke_plan
from lab.fresh_panel_fu.preparation import (authorized, controls_check,
    source_paths, test_paths as campaign_test_paths)
from lab.fresh_panel_fu.protocol import EXPERIMENT, ROOT, assignment
from lab.fresh_panel_fu import retention
from lab.fresh_panel_fu.retention import raw_status


def test_eight_u_then_f_assignments_and_frozen_controls():
    authorized()
    controls = controls_check()
    assert len(controls['controls']) == 4
    for lane in range(4):
        u, f = assignment(2 * lane), assignment(2 * lane + 1)
        assert (u['method'], f['method']) == ('FIXED_U', 'FAITHFUL_DONOR')
        assert (u['topology_seed'], u['optimizer_seed'], u['proposal_seed'],
                u['base_hash'], u['s_result_sha256']) == (
                f['topology_seed'], f['optimizer_seed'], f['proposal_seed'],
                f['base_hash'], f['s_result_sha256'])
    with pytest.raises(ValueError, match='unregistered'):
        assignment(8)


def test_four_stage_lane_uses_afterok_and_no_requeue(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/fresh-panel-fu-test')
    old = None
    for index in (0, 1):
        smoke_path = tmp_path / f'arm-smoke-{index}'
        smoke = smoke_plan(smoke_path, task_id=f'test-smoke-{index}',
            submission_nonce=f'test-smoke-{index}', cluster='galvani',
            user='gfh527', account='gehler', partition='a100-galvani',
            qos='normal', remote_campaign=remote / f'arm-smoke-{index}',
            remote_root=remote / 'repo', remote_python='/usr/bin/python3',
            source_sha256='a' * 64)
        if old:
            smoke = attach(smoke_path, smoke, (old,))
            verify_afterok(smoke_path, smoke, (old,))
        science_path = tmp_path / f'arm-{index}'
        science = science_plan(science_path, remote, f'test-arm-{index}',
                               'a' * 64, '/usr/bin/python3', index)
        smoke_id = dict(job_id=str(1000 + 2 * index), cluster='galvani',
                        user='gfh527', account='gehler', job_name=smoke.job_name)
        science = attach(science_path, science, (smoke_id,))
        verify_afterok(science_path, science, (smoke_id,))
        assert (science.experiment, science.gpus, science.time_limit) == (
            EXPERIMENT, 1, '04:35:00')
        assert '#SBATCH --no-requeue' in (science_path / 'job.sbatch').read_text()
        assert 'lab.fresh_panel_fu.coordinator' in (science_path / 'job.sbatch').read_text()
        old = dict(job_id=str(1001 + 2 * index), cluster='galvani',
                   user='gfh527', account='gehler', job_name=science.job_name)


def test_preflight_requires_exact_old_terminal_census(tmp_path, monkeypatch):
    original = json.loads((ROOT / 'run_data/fresh-panel/deployment.json').read_text())
    prior_h = json.loads((ROOT / 'run_data/fresh-panel-h/deployment.json').read_text())
    jobs = sorted(set(original['jobs'].values()) | set(prior_h['jobs'].values()), key=int)
    assert len(jobs) == 24
    prefix = 'galvani\ngehler gfh527 normal\nState=UP\n'
    def receipt(bad=False):
        return (prefix + ''.join(f'{job}|gfh527|gehler|galvani|'
            f'{"RUNNING" if bad and job == jobs[0] else "COMPLETED"}|0:0\n'
            for job in jobs)).encode()
    monkeypatch.setattr(deploy, 'ssh', lambda command: receipt())
    deploy.preflight(tmp_path)
    assert json.loads((tmp_path / 'preflight.json').read_text())['prior_jobs'] == jobs
    monkeypatch.setattr(deploy, 'ssh', lambda command: receipt(bad=True))
    with pytest.raises(ValueError, match='terminal'):
        deploy.preflight(tmp_path / 'bad')


def test_source_inventory_includes_control_identity():
    paths = source_paths(campaign_test_paths())
    assert ROOT / 'lab/fresh_panel_h/controls.json' in paths
    assert ROOT / 'lab/fresh_panel_fu/worker.py' in paths
    assert ROOT / 'lab/fresh_panel_fu/preregistration.md' in paths


def test_failed_raw_is_retained_without_success_claim(tmp_path):
    case = assignment(0)
    (tmp_path / 'curve.json').write_text('[]')
    import hashlib
    digest = hashlib.sha256((tmp_path / 'curve.json').read_bytes()).hexdigest()
    row = dict(source='a' * 64, assignment=case, method=case['method'],
               allocation=dict(job_id='123'), files={'curve.json': digest})
    (tmp_path / 'result.json').write_text(json.dumps(row))
    assert raw_status(tmp_path, 'a' * 64, 0, False, '123') == 'failed_result_retained'
    with pytest.raises(ValueError, match='identity'):
        raw_status(tmp_path, 'b' * 64, 0, False, '123')


def test_cancelled_before_allocation_keeps_local_controller_ledger(tmp_path, monkeypatch):
    key, job, source = 'arm-1', '123', 'a' * 64
    local = tmp_path / 'prepared' / key
    local.mkdir(parents=True)
    identity = dict(job_id=job, source_sha256=source, cluster='galvani',
                    user='gfh527', account='gehler', task_id='test-' + key)
    (local / 'identity.json').write_text(json.dumps(identity))
    deployment = dict(name='test', source=source, local_root=str(local.parent),
                      jobs={key: job}, remote_root=str(tmp_path / 'remote'))
    monkeypatch.setattr(retention, 'RUN', tmp_path)
    monkeypatch.setattr(retention, 'identity',
                        lambda row, stage: (tmp_path / 'remote', stage, job))
    monkeypatch.setattr(retention, 'remote_dir_exists', lambda path: False)
    monkeypatch.setattr(retention, 'accounting', lambda stage_job: dict(
        job_id=job, user='gfh527', account='gehler', cluster='galvani',
        state='CANCELLED', exit_code='0:0', elapsed='00:00:00',
        node='None', start='Unknown', end='2026-09-27T00:00:00'))
    row = retention.capture_stage(deployment, key)
    assert row['allocation_started'] is False
    assert row['remote_identity_present'] is False
    assert 'identity.json' in row['local_controller_files']
    assert retention.capture_stage(deployment, key) == row


def test_failed_allocation_can_retain_independently_validated_raw(tmp_path, monkeypatch):
    import hashlib
    from lab.fresh_panel_fu import validate
    case = assignment(0)
    row = dict(source='a' * 64, assignment=case, method=case['method'],
               allocation=dict(job_id='123'), files={})
    result = tmp_path / 'result.json'
    result.write_text(json.dumps(row))
    marker = dict(source=row['source'], assignment=case,
                  result_sha256=hashlib.sha256(result.read_bytes()).hexdigest())
    receipt = tmp_path / 'validated.json'
    receipt.write_text(json.dumps(marker))
    calls = []
    monkeypatch.setattr(validate, 'validated',
        lambda *args: calls.append(args))
    assert raw_status(tmp_path, 'a' * 64, 0, False, '123') == 'validated_raw_failed_allocation'
    assert calls == [(tmp_path, 'a' * 64, 0)]
    marker['result_sha256'] = '0' * 64
    receipt.write_text(json.dumps(marker))
    with pytest.raises(ValueError, match='validation receipt'):
        raw_status(tmp_path, 'a' * 64, 0, False, '123')
    assert len(calls) == 1

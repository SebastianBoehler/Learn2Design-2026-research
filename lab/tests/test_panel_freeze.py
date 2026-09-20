"""The sealing entrypoint must reject stale audits and failed development."""
from datetime import datetime
import json
from types import SimpleNamespace
import pytest
from lab.tests.test_panel_seal import seal_fixture


def prepare(tmp_path, monkeypatch):
    from lab.reset_age import seal_panel, panel_seal
    fixture = seal_fixture()
    monkeypatch.setattr(panel_seal, 'SEAL', tmp_path/'seal.json')
    class Clock:
        @staticmethod
        def now(tz):
            return datetime.fromisoformat(fixture['sealed_at'])
    monkeypatch.setattr(seal_panel, 'datetime', Clock)
    report = dict(valid=True, **fixture['development'])
    monkeypatch.setattr(seal_panel, 'validate_capture', lambda path: report)
    monkeypatch.setattr(seal_panel.subprocess, 'check_output',
                        lambda *a, **kw: 'worktree /test/checkout\nHEAD abc\n')
    audit = dict(passed=True, untouched=True, objective_evaluations=0,
                 evaluated_matches=[], reservation_sha256=fixture['reservation_sha256'],
                 observed_at=fixture['panel_audit']['completed_at'],
                 worktrees=[dict(worktree='/test/checkout', passed=True, objective_evaluations=0, evaluated_matches=[])])
    capture, audit_path = tmp_path/'capture.json', tmp_path/'audit.json'
    capture.write_text('[]')
    return SimpleNamespace(module=seal_panel, report=report, audit=audit,
                           capture=capture, audit_path=audit_path, seal=panel_seal.SEAL)


@pytest.mark.parametrize('damage', [None, 'used_panel', 'missing_worktree', 'stale_audit', 'failed_gate', 'failed_worktree', 'used_worktree'])
def test_freeze_admission_and_no_clobber(tmp_path, monkeypatch, damage):
    case = prepare(tmp_path, monkeypatch)
    if damage == 'failed_worktree': case.audit['worktrees'][0]['passed'] = False
    if damage == 'used_worktree': case.audit['worktrees'][0]['evaluated_matches'] = ['raw.json']
    if damage == 'used_panel': case.audit['evaluated_matches'] = ['prior-result.json']
    if damage == 'missing_worktree': case.audit['worktrees'] = []
    if damage == 'stale_audit': case.audit['observed_at'] = '2026-09-10T07:00:00+02:00'
    if damage == 'failed_gate': case.report['results'][0]['rows'][1]['loss'] = .5
    case.audit_path.write_text(json.dumps(case.audit))
    if damage:
        with pytest.raises(ValueError): case.module.freeze_panel(case.capture, case.audit_path)
        assert not case.seal.exists()
    else:
        sealed = case.module.freeze_panel(case.capture, case.audit_path)
        assert json.loads(case.seal.read_text()) == sealed
        assert len(list(tmp_path.glob('seal-validation-*.json'))) == 1
        with pytest.raises(FileExistsError): case.module.freeze_panel(case.capture, case.audit_path)


@pytest.mark.parametrize('damage', ['missing_group', 'wrong_source', 'wrong_job'])
def test_development_rejects_wrong_capture_before_archive_execution(tmp_path, damage):
    from lab.reset_age.development_evidence import validate_capture, RESERVATION
    reserved = json.loads(RESERVATION.read_text())
    records = [dict(deployment=dict(topology=t, stage='development',
        source=reserved['development_source'], **{kind+'_job_id':job
        for kind, job in reserved['development_jobs'][str(t)].items()})) for t in (385,386)]
    if damage == 'missing_group': records.pop()
    if damage == 'wrong_source': records[0]['deployment']['source'] = '0'*64
    if damage == 'wrong_job': records[0]['deployment']['science_job_id'] = '123'
    path = tmp_path/'capture.json'
    path.write_text(json.dumps(records))
    with pytest.raises(ValueError): validate_capture(path)

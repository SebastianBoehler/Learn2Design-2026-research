"""Persistent runner admission and early failure cannot consume a later topology."""
from datetime import datetime, timedelta, timezone
import json
import subprocess
import sys
import pytest


def test_bootstrap_import_needs_no_installed_scientific_packages():
    subprocess.run([sys.executable,'-S','-c','import lab.reset_age.panel_runner'],check=True,timeout=10)


def test_unsealed_runner_never_bootstraps_or_launches(tmp_path,monkeypatch):
    from lab.reset_age import panel_runner,panel_seal
    monkeypatch.setattr(panel_seal,'SEAL',tmp_path/'absent.json')
    def forbidden(*args,**kwargs): raise AssertionError('unexpected process')
    monkeypatch.setattr(panel_runner.subprocess,'run',forbidden)
    with pytest.raises(FileNotFoundError): panel_runner.run(tmp_path,'a','a'*64)


def test_failed_worker_stops_before_the_next_topology(tmp_path,monkeypatch):
    from lab.reset_age import panel_runner
    from lab.public_reference.identity import fingerprint
    source = fingerprint()
    calls = []
    class Clock:
        @staticmethod
        def now(*args): return datetime(2026,9,10,6,tzinfo=timezone.utc)
    monkeypatch.setattr(panel_runner,'datetime',Clock)
    from lab.reset_age.deadline import process_timeout
    monkeypatch.setattr(panel_runner,'process_timeout',lambda cap:process_timeout(cap,Clock.now()))
    def fail(command,**kwargs):
        calls.append((command,kwargs))
        raise subprocess.CalledProcessError(1,command)
    monkeypatch.setattr(panel_runner.subprocess,'run',fail)
    with pytest.raises(subprocess.CalledProcessError):
        panel_runner.run_blocks(tmp_path,'a',source,{1000001:'b'*64})
    assert len(calls)==1
    assert '--age-stage' in calls[0][0] and 'confirmation' in calls[0][0]
    assert (tmp_path/'blocks/0/a/confirmation-context.json').exists()
    assert not (tmp_path/'blocks/1').exists()


def test_failure_receipts_preserve_the_first_error(tmp_path):
    from lab.reset_age.panel_runner import record_failure
    record_failure(tmp_path,'a','a'*64,'first failure')
    record_failure(tmp_path,'a','a'*64,'later exception')
    row = json.loads((tmp_path/'a/science/summary.json').read_text())
    assert row['status']=='failed' and row['error']=='first failure'
    assert json.loads((tmp_path/'failures/a.json').read_text())['error']=='first failure'


def test_known_peer_failure_blocks_even_the_first_worker(tmp_path,monkeypatch):
    from lab.reset_age import panel_runner
    from lab.public_reference.identity import fingerprint
    (tmp_path/'failures').mkdir()
    (tmp_path/'failures/b.json').write_text('{"status":"failed"}')
    def forbidden(*args,**kwargs): raise AssertionError('worker after known peer failure')
    monkeypatch.setattr(panel_runner.subprocess,'run',forbidden)
    with pytest.raises(RuntimeError,match='failed'):
        panel_runner.run_blocks(tmp_path,'a',fingerprint(),{1000001:'b'*64})


def test_all_five_blocks_use_real_pair_validation_and_final_gate(tmp_path,monkeypatch):
    from lab.reset_age import panel_runner
    from lab.reset_age.panel_pair import validate_pair
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
    from lab.tests.panel_results import endpoints
    calls = []
    class Clock:
        @staticmethod
        def now(*args):
            return datetime.fromisoformat('2026-09-10T09:45:00+02:00')+timedelta(seconds=len(calls)*15000)
    monkeypatch.setattr(panel_runner,'datetime',Clock)
    from lab.reset_age.deadline import process_timeout
    monkeypatch.setattr(panel_runner,'process_timeout',lambda cap:process_timeout(cap,Clock.now()))
    monkeypatch.setattr(panel_runner,'require_source',lambda source:None)
    def finished_worker(command,**kwargs):
        index = len(calls)
        directories = endpoints(tmp_path,index)
        result = validate_pair(directories,'a'*64,1000001+index,'b'*64)
        save(directories['b']/'paired-validation.json',result)
        calls.append(command)
        return subprocess.CompletedProcess(command,0)
    monkeypatch.setattr(panel_runner.subprocess,'run',finished_worker)
    panel_runner.run_blocks(tmp_path,'a','a'*64,{t:'b'*64 for t in range(1000001,1000006)})
    result = json.loads((tmp_path/'a/science/summary.json').read_text())
    assert len(calls)==5 and len(result['rows'])==5
    assert result['status']=='success' and result['confirmation_gate_passed']
    assert not result['promotion_authorized']
    assert [row['observed_transition_seconds'] for row in result['rows']] == [[],[600],[600]*2,[600]*3,[600]*4]

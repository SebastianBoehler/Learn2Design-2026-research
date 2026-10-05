"""Offline checks for bounded, read-only campaign monitoring."""
import fcntl
from dataclasses import replace
import json
from pathlib import Path

import pytest

from lab.deadline_panel import snapshot as monitor
from lab.tests.slurm_fixtures import slurm_spec


def prepared(tmp_path, *, intent=True):
    root = Path('/mnt/lustre/work/gehler/gfh527/learn2design/deadline-panel-20260928-1000')
    (tmp_path / 'proposal.json').write_text(json.dumps(dict(
        source_sha256=monitor.SOURCE, remote_root=str(root))))
    if intent:
        directory = tmp_path / 'execution/intents'
        directory.mkdir(parents=True)
        (directory / 'infra.json').write_text(json.dumps(dict(
            stage='infra', keys=['infra-smoke'], source_sha256=monitor.SOURCE)))
        (tmp_path / 'infra-smoke').mkdir()
        batch = b'#!/bin/bash\nexit 0\n'
        campaign = root / 'infra-smoke'
        spec = replace(slurm_spec(tmp_path, batch), source_sha256=monitor.SOURCE,
            cluster='galvani', user='gfh527', account='gehler', campaign_dir=campaign,
            stdout_path=campaign/'logs/%j.out', stderr_path=campaign/'logs/%j.err',
            result_path=campaign/'result.json')
        (tmp_path/'infra-smoke/spec.json').write_text(json.dumps(spec.as_dict()))
        (tmp_path/'infra-smoke/job.sbatch').write_bytes(batch)
    return tmp_path


def test_no_intent_means_no_remote_read(tmp_path, monkeypatch):
    monkeypatch.setattr(monitor, 'remote', lambda *args: pytest.fail('unexpected remote access'))
    row = monitor.snapshot(prepared(tmp_path, intent=False))
    assert row['status'] == 'observed' and row['allocations'] == {}
    assert Path(row['receipt']).is_file()
    assert row['launch_lock_held'] is False


def test_intent_cannot_expand_scope(tmp_path):
    root = prepared(tmp_path)
    path = root / 'execution/intents/infra.json'
    row = json.loads(path.read_text()) | {'keys': ['arm-900']}
    path.write_text(json.dumps(row))
    with pytest.raises(ValueError, match='intent differs'):
        monitor.scope(root)


def test_registration_is_exact_and_immutable(tmp_path):
    root = prepared(tmp_path)
    _, specs = monitor.scope(root)
    spec = specs['infra-smoke']
    assert monitor.register(root, 'infra-smoke', spec, spec.identity('123')) == '123'
    assert monitor.register(root, 'infra-smoke', spec, spec.identity('123')) == '123'
    with pytest.raises(ValueError, match='job ID changed'):
        monitor.register(root, 'infra-smoke', spec, spec.identity('124'))
    with pytest.raises(ValueError, match='identity differs'):
        monitor.register(root, 'infra-smoke', spec, spec.identity('123; sbatch'))


def test_scheduler_uses_only_registered_ids_and_rejects_other_rows(monkeypatch):
    identities = {'123': dict(user='gfh527', account='gehler', job_name='exact-name')}
    calls = []

    def remote(_client, program, commands):
        assert program == monitor.QUERY
        calls.append(commands)
        return {name: dict(returncode=0, stdout='', stderr='') for name in commands}

    monkeypatch.setattr(monitor, 'remote', remote)
    assert monitor.scheduler(None, {}) == {} and calls == []
    monitor.scheduler(None, identities)
    for command in calls[0].values():
        assert command[command.index('--jobs') + 1] == '123'
        assert command[0] in ('squeue', 'sacct')
    monkeypatch.setattr(monitor, 'remote', lambda *args: {'queue': dict(returncode=0,
        stdout='999|gfh527|gehler|exact-name|RUNNING|1:00|4:30|today|node\n', stderr='')})
    with pytest.raises(ValueError, match='outside registered exact IDs'):
        monitor.scheduler(None, identities)


def test_partial_snapshot_excludes_trace_payload(tmp_path, monkeypatch, capsys):
    path = tmp_path / 'partial.json'
    path.write_text(json.dumps(dict(trace=[dict(seconds=21)], scored_seconds=23, eval_count=8)))
    monkeypatch.setattr('sys.argv', ['snapshot', json.dumps({'arm-0': {'partial': str(path)}})])
    exec(compile(monitor.READ, '<remote-read-test>', 'exec'), {})
    row = json.loads(capsys.readouterr().out)['arm-0']['partial']
    assert row == dict(scored_seconds=23, eval_count=8, trace_rows=1, last_sample_seconds=21)


def test_lock_probe_does_not_acquire_launcher_ownership(tmp_path):
    path = tmp_path / 'execution/launch.lock'
    path.parent.mkdir()
    with path.open('w') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert monitor.launch_lock_held(tmp_path) is True
    assert monitor.launch_lock_held(tmp_path) is False

"""A missing-arm rerun must not execute the already completed controls."""
import json
from types import SimpleNamespace
from lab.public_reference import runner


def test_only_requested_arm_executes(tmp_path, monkeypatch):
    from lab.public_reference import screen_audit
    monkeypatch.setattr(screen_audit, 'verify', lambda *a: None)
    monkeypatch.setattr(screen_audit, 'compare_pair', lambda *a: {})
    calls = []
    probe = dict(source='s', identity={}, runtime={}, probe_pid=123)
    def execute(command, **kwargs):
        calls.append(command)
        output = command[command.index('--output')+1]
        with open(output, 'w') as f:
            json.dump(probe, f)
        return SimpleNamespace(check_returncode=lambda: None)
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner, 'require_gpu_free_processes', lambda _: {})
    monkeypatch.setattr(runner.subprocess, 'run', execute)
    monkeypatch.setattr(runner, 'validate', lambda *a: {'method': 'rank4'})
    runner.run(tmp_path/'summary.json', 's', 378, method='rank4')
    assert len(calls) == 2  # shared zero-evaluation probe, then the single arm
    assert '--method' not in calls[0]
    assert calls[1][calls[1].index('--method')+1] == 'rank4'
    assert json.loads((tmp_path/'summary.json').read_text())['rows'] == [{'method': 'rank4'}]


def test_bootstrap_forwards_single_arm(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner.subprocess, 'run', lambda c, **k: calls.append(c))
    runner.run(tmp_path/'summary.json', 's', 378, venv=tmp_path/'venv', method='rank4')
    assert calls[-1][-2:] == ['--method', 'rank4']

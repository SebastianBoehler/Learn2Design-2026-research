"""No retry or overwrite after a failed scientific worker."""
import json
import subprocess
import pytest
from lab.experiments.exp084 import runner


def test_worker_failure_persists_completed_scope_and_does_not_retry(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    calls = []

    def fail(command, **kwargs):
        calls.append(command)
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(runner.subprocess, 'run', fail)
    probe = tmp_path / 'probe.json'
    probe.write_text('{}')
    output, raw = tmp_path / 'result.json', tmp_path / 'raw'
    with pytest.raises(subprocess.CalledProcessError):
        runner.run(output, raw, probe, 'frozen')
    assert len(calls) == 1
    result = json.loads(output.read_text())
    assert result['status'] == 'failed'
    assert result['rows'] == []
    assert result['promotion_authorized'] is False
    before = output.read_bytes()
    with pytest.raises(ValueError, match='fresh'):
        runner.run(output, raw, probe, 'frozen')
    assert output.read_bytes() == before
    assert len(calls) == 1


@pytest.mark.parametrize('failure', ['clock', 'worker', 'identity'])
def test_isolate_result_failure_but_stop_on_identity_drift(tmp_path, monkeypatch, failure):
    from lab.tests.test_exp084_analysis import fixture
    from lab.campaigns.runtime_provenance import canonical_fingerprint, EVALUATOR_PACKAGES
    from lab.experiments.exp084 import protocol
    evaluator = {'packages': {p: {} for p in EVALUATOR_PACKAGES},
                 'sources': {p: 'test-source' for p in EVALUATOR_PACKAGES}}
    monkeypatch.setattr(protocol, 'EXPECTED_EVALUATOR', canonical_fingerprint(evaluator))
    tasks = [t for t in protocol.tasks() if t[3] == 'control'][:3]
    monkeypatch.setattr(protocol, 'tasks', lambda: tasks)
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    calls = []

    def execute(command, **kwargs):
        task = tasks[len(calls)]
        calls.append(task)
        row, _ = fixture(task)
        if len(calls) == 1:
            if failure == 'clock':
                row['scored_seconds'] = 3599
            elif failure == 'identity':
                row['identity'] = {'base_hash': 'wrong'}
            else:
                row['status'] = 'failed'
        destination = command[command.index('--output') + 1]
        from pathlib import Path
        Path(destination).write_text(json.dumps(row))
        return subprocess.CompletedProcess(command, int(failure == 'worker' and len(calls) == 1))

    monkeypatch.setattr(runner.subprocess, 'run', execute)
    _, probe_row = fixture(tasks[0])
    probe = tmp_path / 'probe.json'
    probe.write_text(json.dumps(probe_row))
    output, raw = tmp_path / 'summary.json', tmp_path / 'raw'
    with pytest.raises((RuntimeError, ValueError)):
        runner.run(output, raw, probe, 'frozen')
    summary = json.loads(output.read_text())
    assert summary['status'] == 'failed' and not summary['promotion_authorized']
    if failure == 'identity':
        assert len(calls) == 1 and summary['failures'] == []
    else:
        assert calls == tasks and len(summary['rows']) == 2
        assert len(summary['failures']) == 1
        assert len(list(raw.glob('*.validation.json'))) == 1

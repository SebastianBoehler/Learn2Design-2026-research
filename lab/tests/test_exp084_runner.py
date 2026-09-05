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

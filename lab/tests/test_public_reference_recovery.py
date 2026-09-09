"""Exercise native-style 32-to-8 recovery through the worker's actual log hook."""
import json
from types import SimpleNamespace
import numpy as np
import pytest
from lab.public_reference import worker


@pytest.mark.parametrize('retry_fails', [False, True])
def test_worker_logs_after_recovery_and_preserves_unrecovered_failure(tmp_path, monkeypatch, retry_fails):
    from lab.public_reference import screen_audit
    monkeypatch.setattr(screen_audit, 'install', lambda *args: None)
    runtime = {'jax': {'enable_x64': True, 'default_backend': 'gpu',
                      'devices': [{'device_kind': worker.protocol.GPU}]}}
    identity = {'base_hash': 'test'}
    obj = SimpleNamespace(eval_count=0, time_elapsed=0., loss_history=[],
                          is_feasible_history=[], time_steps=[])
    calls = []

    def warmup(batch):
        calls.append(batch)
        if batch == 32 or retry_fails:
            raise RuntimeError('RESOURCE_EXHAUSTED: Out of memory while trying to allocate 48.17GiB.')

    def log(params, losses):
        obj.eval_count += len(losses)
        obj.loss_history.append(losses)
        obj.is_feasible_history.append([True] * len(losses))
        obj.time_steps.append(1.)
        obj.time_elapsed = 1.

    obj._log = log

    class Native:
        phase_log = []

        def optimize(self, objective, random_seed):
            self.phase_log = ['chunk_size=8']
            try:
                warmup(32)
            except RuntimeError as exc:
                self.phase_log.append(f'screen warm failed, fallback {exc!r}')
                warmup(8)
            self.phase_log.append('donor dist=6 loss=0.373 fill=0.97 topo=HGAFBCHFB-SSSSLSLSSDLL')
            objective._log(np.zeros((8, 2)), np.ones(8))

    monkeypatch.setattr(worker, 'require_source', lambda _: None)
    monkeypatch.setattr(worker, 'collect_runtime_provenance', lambda: runtime)
    monkeypatch.setattr(worker, 'validate_runtime_provenance', lambda *a, **k: None)
    monkeypatch.setattr(worker, 'prepare', lambda *a: (obj, None, identity))
    monkeypatch.setattr(worker, 'require_gpu_free_processes', lambda _: {'gpu_context_absent': True})
    monkeypatch.setattr(worker, 'load', lambda _: (Native(), None))
    probe = tmp_path/'probe.json'
    probe.write_text(json.dumps(dict(identity=identity, runtime=runtime, source='s', probe_pid=123)))
    output = tmp_path/'result.json'
    if retry_fails:
        with pytest.raises(RuntimeError, match='RESOURCE_EXHAUSTED'):
            worker.run(output, 's', 377, 'rank4', probe)
    else:
        worker.run(output, 's', 377, 'rank4', probe)
    row = json.loads(output.read_text())
    assert calls == [32, 8]
    assert row['status'] == ('failed' if retry_fails else 'success')
    assert row['eval_count'] == (0 if retry_fails else 8)
    assert len(row['trace']) == (0 if retry_fails else 1)

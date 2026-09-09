"""The contemporary comparison executes exactly its frozen two-arm order."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from lab.public_reference import runner
from lab.public_reference.mlcloud_plan import prepare_plan


@pytest.mark.parametrize('topology,order', [
    (377, ['rank4_current_selection', 'rank4']),
    (379, ['rank4', 'rank4_current_selection']),
])
def test_repeat_uses_shared_probe_and_isolated_order(tmp_path, monkeypatch, topology, order):
    from lab.public_reference import screen_audit
    monkeypatch.setattr(screen_audit, 'verify', lambda *a: None)
    monkeypatch.setattr(screen_audit, 'compare_pair', lambda *a: {})
    calls = []
    def execute(command, **kwargs):
        calls.append(command)
        row = dict(source='s', identity={}, runtime={}, probe_pid=123)
        if '--method' in command:
            row['method'] = command[command.index('--method') + 1]
        Path(command[command.index('--output') + 1]).write_text(json.dumps(row))
        return SimpleNamespace(check_returncode=lambda: None)
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner, 'require_gpu_free_processes', lambda _: {})
    monkeypatch.setattr(runner.subprocess, 'run', execute)
    monkeypatch.setattr(runner, 'validate', lambda row, *a: {'method': row['method']})
    runner.run(tmp_path/'summary.json', 's', topology, selection_repeat=True)
    assert len(calls) == 3 and '--method' not in calls[0]
    assert [c[c.index('--method')+1] for c in calls[1:]] == order
    assert len({c[c.index('--probe')+1] for c in calls[1:]}) == 1
    assert [r['method'] for r in json.loads((tmp_path/'summary.json').read_text())['rows']] == order


def test_bootstrap_preserves_repeat(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner.subprocess, 'run', lambda c, **k: calls.append(c))
    runner.run(tmp_path/'summary.json', 's', 377, venv=tmp_path/'venv', selection_repeat=True)
    assert calls[-1][-1] == '--selection-repeat'


def test_repeat_budget(tmp_path):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-repeat'),
                        'exp092-repeat-science', 'a'*64, 377, selection_repeat=True)
    assert spec.time_limit == '09:00:00' and spec.gpus == 1
    assert spec.experiment == 'EXP-098-contemporary-selection-pairs'
    assert '--selection-repeat' in (tmp_path/'job.sbatch').read_text()


@pytest.mark.parametrize('topology,method', [(380, None), (377, 'rank4')])
def test_invalid_repeat_rejected_before_execution(tmp_path, monkeypatch, topology, method):
    monkeypatch.setattr(runner, 'require_source', lambda _: pytest.fail('must reject before source or execution'))
    with pytest.raises(ValueError, match='selection repeat'):
        runner.run(tmp_path/'summary.json', 's', topology, method=method, selection_repeat=True)


@pytest.mark.parametrize('method', ['rank4', 'rank4_current_selection', 'control'])
def test_both_methods_capture_same_scored_checkpoints(tmp_path, monkeypatch, method):
    from lab.public_reference import worker, protocol
    from lab.public_reference import screen_audit
    monkeypatch.setattr(screen_audit, 'install', lambda *args: None)
    runtime = {'jax': {'enable_x64': True, 'default_backend': 'gpu',
                       'devices': [{'device_kind': protocol.GPU}]}}
    obj = SimpleNamespace(eval_count=0, time_elapsed=0, loss_history=[],
                          is_feasible_history=[], time_steps=[])
    def log(*args):
        obj.eval_count += 1
        obj.loss_history.append([1.0])
        obj.is_feasible_history.append([True])
        obj.time_steps.append(obj.time_elapsed)
    obj._log = log
    def optimize(objective, **kwargs):
        for seconds in [3601, 3602, 7201]:
            objective.time_elapsed = seconds
            objective._log([0.0])
    monkeypatch.setattr(worker, 'require_source', lambda _: None)
    monkeypatch.setattr(worker, 'collect_runtime_provenance', lambda: runtime)
    monkeypatch.setattr(worker, 'validate_runtime_provenance', lambda *a, **k: None)
    monkeypatch.setattr(worker, 'require_gpu_free_processes', lambda _: {})
    monkeypatch.setattr(worker, 'prepare', lambda *a: (obj, [], {}))
    monkeypatch.setattr(worker, 'load', lambda _: (SimpleNamespace(phase_log=[], optimize=optimize), None))
    probe = tmp_path/'shared.json'
    probe.write_text(json.dumps(dict(source='s', identity={}, runtime=runtime, probe_pid=123)))
    worker.run(tmp_path/'result.json', 's', 377, method=method, probe=probe)
    rows = [json.loads(p.read_text()) for p in sorted(tmp_path.glob('result.checkpoint-*.json'))]
    assert [r['cutoff_seconds'] for r in rows] == [3600, 7200]
    assert [r['eval_count'] for r in rows] == [1, 3]
    assert all(r['status'] == 'partial' and r['method'] == method for r in rows)

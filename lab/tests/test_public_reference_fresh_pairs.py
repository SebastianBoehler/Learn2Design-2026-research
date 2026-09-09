"""Fresh pairs retain full budgets, isolated arms and their shared runtime gate."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from lab.public_reference import protocol, runner, screen_audit
from lab.public_reference.mlcloud_plan import prepare_plan


@pytest.mark.parametrize('topology,order', [
    (383, ('rank4_logit_diversity', 'rank4')),
    (384, ('rank4', 'rank4_logit_diversity')),
])
def test_fresh_pair_plan_and_execution(tmp_path, monkeypatch, topology, order):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-fresh-pair')
    spec = prepare_plan(tmp_path/'plan', remote, 'exp092-fresh-pair-science',
                        'a'*64, topology, fresh_geometry_repeat=True)
    script = (tmp_path/'plan/job.sbatch').read_text()
    assert spec.experiment == 'EXP-105-fresh-geometry-pairs'
    assert spec.time_limit == '09:00:00' and spec.gpus == 1
    assert '--fresh-geometry-repeat' in script
    assert protocol.EXP104_LATEST_START not in script
    calls = []
    def execute(command, **kwargs):
        calls.append(command)
        row = dict(source='s', identity={}, runtime={}, probe_pid=123)
        if '--method' in command:
            row['method'] = command[command.index('--method')+1]
        Path(command[command.index('--output')+1]).write_text(json.dumps(row))
        return SimpleNamespace(check_returncode=lambda: None)
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner, 'require_gpu_free_processes', lambda _: {})
    monkeypatch.setattr(runner.subprocess, 'run', execute)
    monkeypatch.setattr(runner, 'validate', lambda row,*a: {'method': row['method']})
    monkeypatch.setattr(screen_audit, 'verify', lambda *a: None)
    compared = []
    def compare(rows):
        compared.append(set(rows))
        return {'complete_candidate_pool_equal': True}
    monkeypatch.setattr(screen_audit, 'compare_pair', compare)
    runner.run(tmp_path/'summary.json', 's', topology, fresh_geometry_repeat=True)
    assert len(calls) == 3 and '--method' not in calls[0]
    assert tuple(c[c.index('--method')+1] for c in calls[1:]) == order
    assert len({c[c.index('--probe')+1] for c in calls[1:]}) == 1
    assert compared == [set(order)]
    assert json.loads((tmp_path/'summary.json').read_text())['paired_screen']['complete_candidate_pool_equal']


def test_bootstrap_preserves_fresh_pair(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner.subprocess, 'run', lambda c,**k: calls.append(c))
    runner.run(tmp_path/'summary.json', 's', 383, venv=tmp_path/'venv', fresh_geometry_repeat=True)
    assert calls[-1][-1] == '--fresh-geometry-repeat'


@pytest.mark.parametrize('topology,kwargs', [
    (377, {}), (383, {'method': 'rank4'}),
    (383, {'geometry_repeat': True}), (384, {'selection_repeat': True}),
])
def test_conflicting_fresh_modes_fail_before_source(topology, kwargs, tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'require_source', lambda _: pytest.fail('must reject first'))
    with pytest.raises(ValueError, match='fresh geometry repeat'):
        runner.run(tmp_path/'summary.json', 's', topology, fresh_geometry_repeat=True, **kwargs)

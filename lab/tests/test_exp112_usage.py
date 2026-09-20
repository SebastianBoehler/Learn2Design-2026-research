"""Exact EXP112 accounting must preserve other work and charge only once."""
import copy
import importlib.util
from pathlib import Path
import pytest


def helper():
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location('exp112_usage', root/'run_data/exp112/record_usage.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_accounting_releases_only_exact_reservations_and_is_idempotent():
    module = helper()
    deployments = module.registered()
    jobs = [dict(topology=t, kind=k, job_id=d[k+'_job_id'], gpu_seconds=s)
            for t, d in deployments.items() for k, s in [('smoke', 0), ('science', 28800)]]
    active = [dict(source=d['source'], remote_root=d['remote_root'], science_job_id=d['science_job_id'],
                   smoke_job_id=d['smoke_job_id'], provider='MLCloud-Galvani', cluster='galvani',
                   user='gfh527', account='gehler') for d in deployments.values()]
    unrelated = dict(provider='another-provider', science_job_id='2866901')
    prior = dict(entries=[], active_allocations=active+[unrelated], note='preserve')
    snapshot = copy.deepcopy(prior)
    result = module.apply_usage(prior, jobs, 'terminal.json')
    assert prior == snapshot and result['note'] == 'preserve'
    assert result['active_allocations'] == [unrelated]
    assert sum(e['allocated_gpu_hours_accounted'] for e in result['entries']) == 16
    assert module.apply_usage(result, jobs, 'terminal.json') == result
    damaged = copy.deepcopy(prior)
    damaged['active_allocations'][0]['source'] = 'different'
    with pytest.raises(ValueError):
        module.apply_usage(damaged, jobs, 'terminal.json')
    changed = copy.deepcopy(jobs)
    changed[1]['gpu_seconds'] = 28801
    with pytest.raises(ValueError):
        module.apply_usage(result, changed, 'terminal.json')


def test_partial_capture_cannot_charge_or_clean(tmp_path, monkeypatch):
    import json
    import runpy
    import subprocess
    import sys
    module = helper()
    before = (module.ROOT/'lab/round2_usage.json').read_bytes()
    report = tmp_path/'partial.json'
    report.write_text(json.dumps(dict(valid=True, capture=str(module.ROOT/
        'run_data/exp112/scoring-start-capture-20260910-161836.json'))))
    with pytest.raises(Exception):
        module.record_usage(report)
    cleanup = runpy.run_path(str(module.ROOT/'run_data/exp112/cleanup_terminal.py'))
    original = subprocess.run
    def forbid_ssh(command, *args, **kwargs):
        if isinstance(command, list) and command[0] == 'ssh':
            pytest.fail('incomplete evidence must not reach remote cleanup')
        return original(command, *args, **kwargs)
    monkeypatch.setattr(subprocess, 'run', forbid_ssh)
    monkeypatch.setattr(sys, 'argv', ['cleanup_terminal.py', str(report), '--check-only'])
    with pytest.raises(Exception):
        cleanup['main']()
    assert (module.ROOT/'lab/round2_usage.json').read_bytes() == before

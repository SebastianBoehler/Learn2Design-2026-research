"""Exact EXP109 accounting preserves other work and cannot double charge."""
import copy
import importlib.util
import json
from pathlib import Path
import pytest


def helper():
    root=Path(__file__).resolve().parents[2]
    spec=importlib.util.spec_from_file_location('exp109_usage',root/'run_data/exp109/record_usage.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def test_exact_terminal_charges_are_idempotent_and_preserve_other_reservations():
    module=helper()
    deployments=module.registered()
    jobs=[dict(topology=t,kind=kind,job_id=d[kind+'_job_id'],gpu_seconds=seconds)
          for t,d in deployments.items() for kind,seconds in [('smoke',0),('science',28800)]]
    unrelated={'science_job_id':'2865285','source':'another','provider':'other'}
    active=[dict(source=d['source'],remote_root=d['remote_root'],science_job_id=d['science_job_id'],
                 smoke_job_id=d['smoke_job_id'],provider='MLCloud-Galvani',cluster='galvani',
                 user='gfh527',account='gehler') for d in deployments.values()]
    prior=dict(entries=[dict(provider='other',resource_id='7')],active_allocations=active+[unrelated],note='keep')
    snapshot=copy.deepcopy(prior)
    result=module.apply_usage(prior,jobs,'terminal-validation.json')
    assert prior==snapshot
    assert result['active_allocations']==[unrelated] and result['note']=='keep'
    assert len(result['entries'])==5 and result['entries'][0]==prior['entries'][0]
    assert sum(e.get('allocated_gpu_hours_accounted',0) for e in result['entries'])==16
    assert module.apply_usage(result,jobs,'terminal-validation.json')==result
    changed=copy.deepcopy(jobs);changed[1]['gpu_seconds']=28801
    with pytest.raises(ValueError):module.apply_usage(result,changed,'terminal-validation.json')
    bad=copy.deepcopy(prior);bad['active_allocations'][0]['source']='different'
    with pytest.raises(ValueError):module.apply_usage(bad,jobs,'terminal-validation.json')


def test_partial_capture_cannot_change_actual_usage_ledger(tmp_path):
    module=helper()
    before=(module.ROOT/'lab/round2_usage.json').read_bytes()
    report=tmp_path/'partial.json'
    report.write_text(json.dumps(dict(valid=True,capture=str(module.ROOT/
        'run_data/exp109/scoring-start-capture-20260910-102114.json'))))
    with pytest.raises(Exception):module.record_usage(report)
    assert (module.ROOT/'lab/round2_usage.json').read_bytes()==before

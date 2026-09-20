"""Actual confirmation allocation charges are recorded once without losing other work."""
import pytest


def test_usage_is_idempotent_and_preserves_unrelated_entries():
    from lab.reset_age.panel_usage import apply_usage
    usage=dict(entries=[dict(provider='RunPod',resource_id='other',allocated_gpu_hours_accounted=2)],
               active_allocations=[dict(source='else',science_job_id='900')],other='preserved')
    deployment=dict(source='a'*64,remote_root='/exact',lanes={'a':dict(smoke_job_id='101',science_job_id='102'),
                                                         'b':dict(smoke_job_id='103',science_job_id='104')})
    jobs=[dict(job_id=str(job),lane=lane,kind=kind,gpu_seconds=seconds)
          for job,lane,kind,seconds in [(101,'a','smoke',2),(102,'a','science',75600),
                                        (103,'b','smoke',2),(104,'b','science',75600)]]
    first=apply_usage(usage,deployment,jobs,'validation.json','cleanup.json')
    assert len(first['entries'])==5 and first['entries'][0]==usage['entries'][0]
    assert first['entries'][2]['allocated_gpu_hours_accounted']==21
    assert first['active_allocations']==usage['active_allocations'] and first['other']=='preserved'
    assert apply_usage(first,deployment,jobs,'validation.json','cleanup.json')==first
    jobs[0]['gpu_seconds']=3
    with pytest.raises(ValueError):apply_usage(first,deployment,jobs,'validation.json','cleanup.json')


def test_concurrent_deployments_cannot_lose_other_ledger_charges(tmp_path,monkeypatch):
    import hashlib
    import json
    from pathlib import Path
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor
    from lab.reset_age import panel_usage,panel_capture
    monkeypatch.setattr(panel_usage,'ROOT',tmp_path);monkeypatch.setattr(panel_capture,'ROOT',tmp_path)
    ledger=tmp_path/'lab/round2_usage.json';ledger.parent.mkdir()
    ledger.write_text(json.dumps(dict(entries=[dict(provider='RunPod',resource_id='other')],active_allocations=[])))
    reports={};indices=[]
    for offset in (0,1):
        name=f'exp108-confirmation-20260910-09450{offset}-aaaaaaaa'
        local=tmp_path/'run_data/exp108'/name;local.mkdir(parents=True)
        first=101+offset*100
        jobs=[dict(job_id=str(first+i),lane=lane,kind=kind,gpu_seconds=seconds)
            for i,(lane,kind,seconds) in enumerate([('a','smoke',2),('a','science',75600),('b','smoke',2),('b','science',75600)])]
        deployment=dict(name=name,source='a'*64,stage='confirmation',local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,
            lanes={lane:{kind+'_job_id':job['job_id'] for kind in ('smoke','science')
                         for job in jobs if job['lane']==lane and job['kind']==kind} for lane in ('a','b')})
        index=local/'capture-index.json';indices.append(index)
        index.write_text(json.dumps(dict(deployment=deployment,hashes_sha256='f'*64)))
        report=dict(terminal_closure_validated=True,lifecycle=dict(jobs=jobs,allocation_gpu_seconds=151204))
        reports[index]=report
        validation=local/'terminal-validation.json';validation.write_text(json.dumps(report))
        (local/'cleanup-intent.json').write_text(json.dumps(dict(validation_sha256=hashlib.sha256(validation.read_bytes()).hexdigest())))
        (local/'cleanup.json').write_text(json.dumps(dict(removed_root=deployment['remote_root'],source='a'*64,
            job_ids=sorted(job['job_id'] for job in jobs),retained_inventory_sha256='f'*64,
            queue_exclusion_verified=True,remaining_campaign_bytes=0)))
    barrier=threading.Barrier(2)
    def validated(index,**kwargs):barrier.wait(timeout=5);return reports[index]
    monkeypatch.setattr(panel_usage,'validate_capture',validated)
    original=Path.read_text
    def read(path,*args,**kwargs):
        contents=original(path,*args,**kwargs)
        if path==ledger:time.sleep(.1)
        return contents
    monkeypatch.setattr(Path,'read_text',read)
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(panel_usage.record_usage,indices))
    assert len(json.loads(ledger.read_text())['entries'])==9

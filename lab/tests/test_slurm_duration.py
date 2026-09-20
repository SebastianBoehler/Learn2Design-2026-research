"""Canonical Slurm day/hour rendering preserves strict identity recovery."""
from dataclasses import replace
import json
import pytest
from lab.campaigns.slurm_job_validation import duration_seconds,require_job
from lab.campaigns.slurm_records import is_recoverable_inspection_failure
from lab.campaigns.slurm_controller import SlurmController
from lab.tests.slurm_fixtures import FakeScheduler,slurm_spec


def test_duration_normalization_is_exact():
    assert duration_seconds('47:55:00')==duration_seconds('1-23:55:00')==172500
    for invalid in ('UNLIMITED','47:60:00','-1:00:00','1:02'):
        with pytest.raises(ValueError):
            duration_seconds(invalid)


def test_equivalent_duration_passes_but_longer_does_not(tmp_path):
    spec = replace(slurm_spec(tmp_path,b'x'),time_limit='47:55:00',controller_timeout_seconds=200000)
    job = replace(FakeScheduler(spec.result_path).job,time_limit='1-23:55:00')
    require_job(spec,job,'417',held=True)
    with pytest.raises(RuntimeError,match='time_limit'):
        require_job(spec,replace(job,time_limit='2-00:00:00'),'417',held=True)


def test_recover_exact_normalization_failure_without_resubmitting(tmp_path):
    batch = b'#!/bin/bash\n'
    spec = replace(slurm_spec(tmp_path,batch),time_limit='47:55:00',controller_timeout_seconds=200000)
    scheduler = FakeScheduler(spec.result_path)
    scheduler.job = replace(scheduler.job,time_limit='1-23:55:00')
    controller = SlurmController(scheduler,control_root=tmp_path/'control')
    original = controller._persist_identity_before_release

    def interrupted(current,job_id):
        row = dict(current.identity(job_id),schema='learn2design.slurm-failure.v1',
            phase='identity-quarantine',error='Slurm time_limit mismatch',error_type='RuntimeError',
            cleanup_status='not-attempted-identity-mismatch',observed=scheduler.job.__dict__)
        (current.campaign_dir/'failure.json').write_text(json.dumps(row))
        raise RuntimeError('simulated historical controller normalization failure')

    controller._persist_identity_before_release = interrupted
    with pytest.raises(RuntimeError,match='simulated'):
        controller.run(spec,batch)
    controller._persist_identity_before_release = original
    controller.recover(spec,batch)
    assert scheduler.submissions==1 and scheduler.released==['417'] and scheduler.cancelled==[]
    path = spec.campaign_dir/'failure.json'
    assert path.exists()
    row = json.loads(path.read_text())
    for field,value in (('account','other-account'),('time_limit','2-00:00:00'),('held',False)):
        changed = dict(row,observed=dict(row['observed'],**{field:value}))
        path.write_text(json.dumps(changed))
        assert not is_recoverable_inspection_failure(spec,path,'417')

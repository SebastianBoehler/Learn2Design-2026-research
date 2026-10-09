"""Bind all validated confirmation science to complete successful allocation lifecycles."""
from datetime import datetime, timedelta
import json
from pathlib import Path
from zoneinfo import ZoneInfo
from .panel_evidence import validate_pairs
from .panel_lifecycle import validate_lifecycle
from .panel_schedule import assignment, timestamp


def scheduler_time(value):
    parsed=datetime.fromisoformat(value)
    return parsed.replace(tzinfo=ZoneInfo('Europe/Berlin')) if parsed.tzinfo is None else parsed


def validate_terminal(root,deployment,bases,*,retained_from=None):
    expected_jobs=dict(source=deployment['source'],jobs={lane:deployment['lanes'][lane]['science_job_id'] for lane in ('a','b')})
    if json.loads((root/'jobs.json').read_text())!=expected_jobs:
        raise ValueError('confirmation raw job registry differs from terminal deployment')
    origin=Path(deployment['remote_root']) if retained_from is None else retained_from
    science=validate_pairs(root,deployment['source'],bases,origin)
    if science['complete_pairs']!=5 or science['failures']:
        raise ValueError('confirmation terminal closure requires five complete valid pairs')
    lifecycle=validate_lifecycle(root,deployment)
    for allocation in lifecycle['jobs']:
        start,end=map(scheduler_time,[allocation['started_at'],allocation['ended_at']])
        if (end-start).total_seconds()!=allocation['gpu_seconds']:
            raise ValueError('confirmation allocation timestamps disagree with elapsed accounting')
    expected=dict(status='success',source=deployment['source'],rows=science['pairs'],
        confirmation_gate_passed=science['confirmation_gate_passed'],promotion_authorized=False)
    for lane in ('a','b'):
        if json.loads((root/lane/'science/summary.json').read_text())!=expected:
            raise ValueError('confirmation allocation summary disagrees with raw five-pair evidence')
        allocation=next(row for row in lifecycle['jobs'] if row['lane']==lane and row['kind']=='science')
        start,end=map(scheduler_time,[allocation['started_at'],allocation['ended_at']])
        smoke=next(row for row in lifecycle['jobs'] if row['lane']==lane and row['kind']=='smoke')
        if start<scheduler_time(smoke['ended_at']):
            raise ValueError('confirmation science started before its smoke completed')
        for pair in science['pairs']:
            _,method=assignment(lane,pair['index'])
            scoring=timestamp(pair['scoring_starts'][lane])
            finish=scoring+timedelta(seconds=pair['rows'][method]['scored_seconds'])
            if scoring<start or finish>end+timedelta(seconds=1):
                raise ValueError('confirmation science falls outside its exact allocation')
    return dict(science,lifecycle=lifecycle,terminal_closure_validated=True,
                cleanup_performed=False,queue_exclusion_verified=False)

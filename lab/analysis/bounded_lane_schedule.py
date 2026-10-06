"""Deterministic full-lane admission arithmetic; never assumes queue capacity."""
from datetime import datetime, timedelta


def bounded_schedule(cases, science_finish, retention_finish, *, manager_start=None,
                     manager_seconds=108000, supervisor_margin=240,
                     qualification_seconds=1500, science_stage_seconds=16800,
                     lane_margin=900, infrastructure_seconds=240):
    if cases < 1:
        raise ValueError('At least one complete case is required')
    if science_finish.tzinfo is None or retention_finish.tzinfo is None:
        raise ValueError('Timezone-aware deadlines required')
    if retention_finish <= science_finish:
        raise ValueError('Retention must follow science finish')
    effective_finish = science_finish
    if manager_start is not None:
        if manager_start.tzinfo is None:
            raise ValueError('Timezone-aware manager start required')
        effective_finish = min(science_finish, manager_start +
                               timedelta(seconds=manager_seconds-supervisor_margin))
    lane_seconds = qualification_seconds + cases*science_stage_seconds + lane_margin
    latest = effective_finish-timedelta(seconds=lane_seconds)
    return dict(cases=cases, lane_seconds=lane_seconds,
                gpu_cap_including_infrastructure=lane_seconds+infrastructure_seconds,
                effective_science_finish=effective_finish.isoformat(),
                latest_gpu_start=latest.isoformat(),
                latest_infrastructure_start_no_queue=(latest-timedelta(seconds=infrastructure_seconds)).isoformat(),
                retention_seconds=(retention_finish-science_finish).total_seconds(),
                capacity_observed=False, queue_seconds_unbounded=True)

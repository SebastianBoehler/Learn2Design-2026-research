from datetime import datetime

import pytest

from lab.analysis.bounded_lane_schedule import bounded_schedule

SCIENCE = datetime.fromisoformat('2026-10-07T19:15:00+02:00')
RETENTION = datetime.fromisoformat('2026-10-07T20:00:00+02:00')


def test_complete_four_case_cap_and_latest_start():
    result = bounded_schedule(4, SCIENCE, RETENTION)
    assert result['lane_seconds'] == 69600
    assert result['latest_gpu_start'] == '2026-10-06T23:55:00+02:00'
    assert result['gpu_cap_including_infrastructure'] == 69840
    assert result['queue_seconds_unbounded']


def test_cpu_supervisor_lifetime_can_be_stricter_than_absolute_cutoff():
    result = bounded_schedule(4, SCIENCE, RETENTION,
        manager_start=datetime.fromisoformat('2026-10-06T13:00:00+02:00'))
    assert result['effective_science_finish'] == '2026-10-07T18:56:00+02:00'
    assert result['latest_gpu_start'] == '2026-10-06T23:36:00+02:00'
    assert result['latest_infrastructure_start_no_queue'] == '2026-10-06T23:32:00+02:00'


def test_deadlines_need_timezone_and_retention():
    with pytest.raises(ValueError, match='Timezone'):
        bounded_schedule(3, SCIENCE.replace(tzinfo=None), RETENTION)
    with pytest.raises(ValueError, match='Retention'):
        bounded_schedule(3, SCIENCE, SCIENCE)

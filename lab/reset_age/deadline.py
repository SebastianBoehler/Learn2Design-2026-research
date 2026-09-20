"""Fail before scoring if its complete budget cannot meet the approved deadline."""
from datetime import datetime, timedelta
from .protocol import DEADLINE


def require_score_admission(stage, arm_index, now=None):
    now = now or datetime.now().astimezone()
    if now.tzinfo is None or arm_index not in (0, 1):
        raise ValueError('invalid score admission identity')
    cutoff = datetime.fromisoformat(DEADLINE) - timedelta(
        seconds=5400 if stage=='diagnostic' else 14400)
    if stage == 'diagnostic':
        cutoff = datetime.fromisoformat(('2026-09-09T20:20:00+02:00',
                                         '2026-09-09T22:00:00+02:00')[arm_index])
    if stage == 'development':
        cutoff = datetime.fromisoformat(('2026-09-09T23:50:00+02:00',
                                         '2026-09-10T04:00:00+02:00')[arm_index])
    if stage == 'mixed-development':
        cutoff = datetime.fromisoformat(('2026-09-10T11:00:00+02:00',
                                         '2026-09-10T15:30:00+02:00')[arm_index])
    if stage == 'submission-comparison':
        cutoff = datetime.fromisoformat(('2026-09-10T21:30:00+02:00',
                                         '2026-09-11T02:00:00+02:00')[arm_index])
    if now > cutoff:
        raise RuntimeError('complete scored arm cannot meet approved deadline')


def process_timeout(cap, now=None):
    now = now or datetime.now().astimezone()
    remaining = (datetime.fromisoformat(DEADLINE)-now).total_seconds()
    if remaining <= 0:
        raise RuntimeError('absolute Friday science deadline passed')
    return min(cap, remaining)

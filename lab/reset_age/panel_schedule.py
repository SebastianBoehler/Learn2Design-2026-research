"""Fixed crossover assignments and admission for the complete remaining panel."""
from datetime import datetime, timedelta
from math import isfinite

from .protocol import DEADLINE, METHODS


def assignment(lane, index):
    if lane not in ('a', 'b') or type(index) is not int or not 0 <= index < 5:
        raise ValueError('invalid confirmation lane or block')
    return 1000001 + index, METHODS[(index + (lane == 'a')) % 2]


def timestamp(value):
    parsed = datetime.fromisoformat(value) if isinstance(value, str) else value
    if not isinstance(parsed, datetime) or parsed.utcoffset() is None:
        raise ValueError('confirmation timestamps require a timezone')
    return parsed


def require_remaining(index, now, observed_transition_seconds=()):
    assignment('a', index)
    now = timestamp(now)
    transitions = tuple(observed_transition_seconds)
    if any(not isfinite(x) or x < 0 for x in transitions):
        raise ValueError('invalid observed confirmation transition')
    gap = max((600, *transitions))
    remaining = timedelta(seconds=(5-index)*14400 + (4-index)*gap)
    cutoff = timestamp(DEADLINE) - remaining
    if index == 0:
        cutoff = min(cutoff, timestamp('2026-09-10T10:15:00+02:00'))
    if now > cutoff:
        raise RuntimeError('complete remaining confirmation panel cannot meet deadline')


def validate_starts(first, second):
    skew = abs((timestamp(first) - timestamp(second)).total_seconds())
    if skew > 300:
        raise ValueError('confirmation scored-start skew exceeds five minutes')
    return skew

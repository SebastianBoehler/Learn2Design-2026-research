"""Keep native four-hour schedules while the real Objective stops at25minutes."""
from .protocol import SCHEDULE_SECONDS


class PrefixObjective:
    """All calls and the hard budget belong to the real, unmodified Objective."""
    __slots__ = ('_objective',)

    def __init__(self, objective):
        object.__setattr__(self, '_objective', objective)

    def __getattr__(self, name):
        return getattr(self._objective, name)

    def __setattr__(self, name, value):
        setattr(self._objective, name, value)

    @property
    def max_time(self):
        return SCHEDULE_SECONDS

    @property
    def budget_progress_fraction(self):
        return min(1.0, max(0.0, self._objective.time_elapsed / SCHEDULE_SECONDS))

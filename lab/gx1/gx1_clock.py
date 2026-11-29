"""GX1 SPLIT clock: a window view of one Objective, so two global40 searches share one 4-hour run.

The view forwards everything to the Objective (evaluations, logging, warmups, eval counts, its official clock) and
only re-expresses the budget for the window [t0, t0 + length) of the Objective's own clock (objective seconds):
time_elapsed and budget_progress_fraction are window-relative, _max_time is the window length, time_left is the
window's remainder, and budget_exceeded is true at the window end or when the Objective's own budget is spent.
Half A: window [0, budget/2). Half B: window [end of A, budget), opened when A's last call returns.
"""


class WindowView:
    _OWN = ("_obj", "t0", "length")

    def __init__(self, objective, t0, length):
        object.__setattr__(self, "_obj", objective)
        object.__setattr__(self, "t0", float(t0))
        object.__setattr__(self, "length", float(length))

    def open(self, t0, length):
        """Move the window (half B)."""
        object.__setattr__(self, "t0", float(t0))
        object.__setattr__(self, "length", float(length))

    @property
    def time_elapsed(self):
        return max(0.0, float(self._obj.time_elapsed) - self.t0)

    @property
    def _max_time(self):
        return self.length

    @property
    def time_left(self):
        return max(0.0, self.length - self.time_elapsed)

    @property
    def budget_progress_fraction(self):
        return min(1.0, self.time_elapsed / self.length) if self.length > 0 else 1.0

    @property
    def budget_exceeded(self):
        return bool(self._obj.budget_exceeded) or self.time_elapsed >= self.length

    def __getattr__(self, name):
        return getattr(self._obj, name)

    def __setattr__(self, name, value):
        setattr(self._obj, name, value)

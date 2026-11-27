"""HX3 clocks: the HX1 wall clock with timing extras, and an optional fixed-evaluation-budget clock for screens.

Budget mode: the candidate sees a *virtual* clock, seconds = charged full-eval equivalents / ref_rate. A full-fidelity
row costs 1, a low-fi row costs LOWFI_COST[nfreq] (measured relative cost per row). The budget ends after
`eval_budget` equivalents. Compile and setup are not charged, so the score does not depend on GPU packing, cache
state or node load, and two runs of a deterministic candidate give the same best. Wall-clock stays the reported
final metric (official clock); budget mode is a screening device only.
"""
import time
import types

import numpy as np

from context import BudgetExhausted, Clock, Context  # lab/hx1 (frozen)

# Relative per-row cost of a low-fi evaluation vs the 50-frequency engine (placeholder nfreq/50; the HX3 checks
# replace it with measured values passed by --lowfi-cost).
LOWFI_COST = {5: 0.1, 10: 0.2, 25: 0.5}


class WallClock(Clock):
    """HX1's wall clock plus a first-low-fi mark and charged-equivalent bookkeeping (no behaviour change)."""

    def __init__(self, t0, budget, trace_path=None):
        super().__init__(t0, budget, trace_path)
        self.equiv, self.first_lowfi_s, self.first_eval_wall_s = 0.0, {}, None
        self.wall_t0 = t0

    def see(self, merits, z):
        if self.first_eval_wall_s is None:
            self.first_eval_wall_s = round(self.wall(), 2)
        super().see(merits, z)

    def charge(self, units):
        self.equiv += float(units)

    def wall(self):
        return time.time() - self.wall_t0


class EvalBudgetClock(WallClock):
    """Virtual time = equivalents / ref_rate; out() when equivalents reach the budget. Trace and marks are in
    virtual seconds; `wall_trace` keeps (wall seconds, best, evals)."""

    def __init__(self, t0, eval_budget, ref_rate, trace_path=None):
        super().__init__(t0, eval_budget / ref_rate, trace_path)
        self.eval_budget, self.ref_rate, self.wall_trace = float(eval_budget), float(ref_rate), []

    def elapsed(self):
        return self.equiv / self.ref_rate

    def out(self):
        return self.equiv >= self.eval_budget

    def see(self, merits, z):
        self.charge(len(merits))  # charge before scoring, so trace times include this batch
        n_before = len(self.trace)
        super().see(merits, z)
        if len(self.trace) > n_before:
            self.wall_trace.append((round(self.wall(), 2), self.best, self.evals))


class Context3(Context):
    """HX1 Context; low-fi rows are charged to the clock per chunk (budget mode stops inside a large call) and the
    first low-fi call per nfreq (engine build + compile) is timed."""

    def __init__(self, *a, lowfi_cost=None, **k):
        super().__init__(*a, **k)
        self.lowfi_cost = {int(n): float(c) for n, c in (lowfi_cost or LOWFI_COST).items()}
        self.lowfi_by_nfreq = {}

    def eval_z(self, Z):
        if not isinstance(self.clock, EvalBudgetClock):  # wall mode: charge after the fact (bookkeeping only)
            m, g = super().eval_z(Z)
            self.clock.charge(len(m))
            return m, g
        return super().eval_z(Z)

    def eval_z_lowfi(self, Z, nfreq):
        Z = np.atleast_2d(np.asarray(Z, dtype=np.float64))
        first = nfreq not in self.lowfi_cache
        merits, grads = np.empty(len(Z)), np.empty((len(Z), self.dim))
        for i in range(0, max(len(Z), 1), self.chunk):
            part = Z[i:i + self.chunk]
            if len(part) == 0:
                break
            m, g = super().eval_z_lowfi(part, nfreq)
            if first:
                self.clock.first_lowfi_s[str(nfreq)] = round(self.clock.wall(), 2)
                first = False
            self.clock.charge(len(part) * self.lowfi_cost.get(int(nfreq), 1.0))
            self.lowfi_by_nfreq[str(nfreq)] = self.lowfi_by_nfreq.get(str(nfreq), 0) + len(part)
            merits[i:i + len(part)], grads[i:i + len(part)] = m, g
        return merits, grads


class VirtualTime(types.SimpleNamespace):
    """Stand-in for the `time` module inside a candidate in budget mode: time()/perf_counter()/monotonic() follow
    the virtual clock (offset to look like epoch time), sleep() is a no-op."""

    def __init__(self, clock, base=1.7e9):
        def now():
            return base + clock.elapsed()
        super().__init__(time=now, perf_counter=now, monotonic=now, process_time=now, sleep=lambda s: None,
                         time_ns=lambda: int(now() * 1e9), perf_counter_ns=lambda: int(now() * 1e9))


def virtualise_time(mod, clock):
    """Point a candidate module's `time` references (module or imported functions) at the virtual clock.
    Returns the names patched. A candidate that imports time inside a function is not covered (checked by the
    determinism test, not assumed)."""
    vt, patched = VirtualTime(clock), []
    real = {time.time: "time", time.perf_counter: "perf_counter", time.monotonic: "monotonic",
            time.process_time: "process_time", time.sleep: "sleep"}
    for name, val in list(vars(mod).items()):
        if val is time:
            vars(mod)[name] = vt
            patched.append(name)
        elif callable(val) and _hashable(val) and val in real:
            vars(mod)[name] = getattr(vt, real[val])
            patched.append(name)
    return patched


def _hashable(v):
    try:
        hash(v)
        return True
    except TypeError:
        return False


__all__ = ["BudgetExhausted", "Context3", "EvalBudgetClock", "LOWFI_COST", "WallClock", "virtualise_time"]

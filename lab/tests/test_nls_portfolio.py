import pytest

from lab.nls.portfolio import SegmentObjective


class StrictObjective:
    """Enforces the Objective lifecycle: one start, warmups/space setup only before it."""

    def __init__(self, max_time=30.0):
        self.started, self.time_elapsed, self.max_time = False, 0.0, max_time
        self.calls = []

    @property
    def budget_exceeded(self):
        return self.started and self.time_elapsed >= self.max_time

    def start_logging(self):
        if self.started:
            raise RuntimeError('start_logging twice')
        self.started = True

    def set_space_mode(self, *args, **kwargs):
        if self.started:
            raise RuntimeError('space mode after logging')

    def warmup_vmap_value_aux(self, batch_size):
        if self.started:
            raise RuntimeError('warmup after logging')
        if batch_size == 32:
            raise MemoryError('RESOURCE_EXHAUSTED')

    def vmap_value_aux(self, batch_size):
        self.time_elapsed += 1.0
        self.calls.append(batch_size)


def n_like(obj):
    """Mimics N's call order: setup, screen warmup with fallback, start, timed loop."""
    obj.set_space_mode(True)
    chunk = 32
    try:
        obj.warmup_vmap_value_aux(batch_size=chunk)
    except Exception:
        chunk = 8
        obj.warmup_vmap_value_aux(batch_size=chunk)
    obj.start_logging()
    while not obj.budget_exceeded:
        obj.vmap_value_aux(chunk)


def test_segments_share_one_clock_and_replay_warmup_outcomes():
    real, warmups = StrictObjective(max_time=30.0), {}
    for _ in range(3):
        n_like(SegmentObjective(real, 10.0, warmups))
    assert real.time_elapsed == 30.0
    assert real.calls == [8] * 30  # segment 2/3 never tried the batch that ran out of memory


def test_unwarmed_configuration_after_start_is_refused():
    real, warmups = StrictObjective(), {}
    n_like(SegmentObjective(real, 5.0, warmups))
    seg = SegmentObjective(real, 5.0, warmups)
    with pytest.raises(RuntimeError, match='unwarmed'):
        seg.warmup_vmap_value_aux(batch_size=16)


def test_segment_best_uses_only_its_own_window():
    import numpy as np
    from types import SimpleNamespace
    from lab.nls.portfolio import segment_best
    obj = SimpleNamespace(loss_history=[np.array([0.2, 0.1]), np.array([0.5, 0.4]), np.array([0.3])],
                          is_feasible_history=[np.array([True, True]), np.array([True, False]), np.array([True])],
                          time_steps=[1.0, 6.0, 7.0])
    assert segment_best(obj, 0.0, 5.0) == 0.1
    assert segment_best(obj, 5.0, 10.0) == 0.3  # worse than the global best, still reported

"""B's scientific contracts: state survives pausing and allocation uses logged loss."""
import jax
import numpy as np
import pytest

from lab.final_round_b.checkpoint import read_checkpoint, write_checkpoint
from lab.final_round_b.kernel import advance
from lab.final_round_b.schedule import Schedule
from lab.final_round_b.state import State

jax.config.update('jax_enable_x64', True)


def state():
    return State.create(np.arange(32 * 3).reshape(32, 3) / 100, 17)


def test_pause_preserves_points_moments_counters_and_rng():
    s = state()
    before = s.arrays()
    s.update(np.arange(16), np.ones((16, 3)), .2, 0., (.9, .99, 1e-8, 1.))
    for name, value in before.items():
        assert np.array_equal(s.arrays()[name][16:], value[16:]), name
    assert np.all(s.count[:16] == 1) and np.all(s.count[16:] == 0)


def test_interleaving_preserves_each_chain_at_forced_identical_progress():
    one, two = state(), state()
    config = (.9, .99, 1e-8, 1.)
    for _ in range(3):
        one.update(np.arange(16), np.ones((16, 3)), .2, .1, config)
        one.update(np.arange(16, 32), np.ones((16, 3)), .2, .1, config)
    for _ in range(3):
        two.update(np.arange(16, 32), np.ones((16, 3)), .2, .1, config)
        two.update(np.arange(16), np.ones((16, 3)), .2, .1, config)
    for name, value in one.arrays().items():
        assert np.array_equal(value, two.arrays()[name]), name


def test_roundtrip_preserves_schedule_failure_and_full_arrays(tmp_path):
    s = state()
    s.observe(np.arange(32), np.arange(32)[::-1], np.ones(32, bool), s.x)
    schedule = Schedule(100., 600.)
    schedule.advance(170., s)
    schedule.advance(260., s)
    s.update(schedule.active, np.ones((16, 3)), .1, 0., (.9, .99, 1e-8, 1.))
    metadata = dict(schedule=schedule.record(), failures=['explicit failure'])
    write_checkpoint(tmp_path, s, metadata)
    restored, record = read_checkpoint(tmp_path)
    for name, value in s.arrays().items():
        assert np.array_equal(value, restored.arrays()[name]), name
    resumed = Schedule.restore(record['schedule'])
    assert np.array_equal(resumed.active, schedule.active)
    old = list(resumed.events)
    resumed.advance(260., restored)
    assert resumed.events == old
    assert record['failures'] == ['explicit failure']


def test_checkpoint_rejects_array_corruption(tmp_path):
    write_checkpoint(tmp_path, state(), {})
    path = tmp_path / 'state.npz'
    path.write_bytes(path.read_bytes() + b'corruption')
    with pytest.raises(ValueError, match='hash'):
        read_checkpoint(tmp_path)


def test_protection_uses_feasible_loss_ties_and_missing_last():
    s = state()
    ids = np.arange(32)
    s.observe(ids, -np.arange(32), ids < 4, s.x)
    q = Schedule(100., 900.)
    q.advance(201., s)
    assert q.epoch == 1
    q.advance(301., s)
    assert q.protected.tolist() == [3, 2, 1, 0, 4, 5, 6, 7]
    assert len(set(q.active)) == 16


def test_allocation_accounts_actual_overshoot_and_preserves_every_state():
    s = state()
    q = Schedule(100., 900.)
    q.advance(202., s)
    assert np.all(s.active_seconds[:16] == 102.)
    assert np.all(s.active_seconds[16:] == 0.)
    assert q.events[-1]['overshoot_seconds'] == 2.
    for t in (303., 404., 505., 606., 707., 808., 909.):
        q.advance(t, s)
    assert set(q.epochs_entered) == set(range(8))
    assert sum(s.active_seconds) == pytest.approx(16 * 809)


def test_compiled_kernel_matches_native_adam_and_perchain_rng():
    s = state()
    x, m, v, count, keys = advance(s.x[:16], s.m[:16], s.v[:16],
        s.count[:16], s.keys[:16], np.full((16, 3), 2.), .2, 0., .9, .99, 1e-8, 1.)
    assert np.all(np.asarray(count) == 1)
    expected = s.x[:16] - .2 * (1 / np.sqrt(3)) / (1 / np.sqrt(3) + 1e-8)
    np.testing.assert_allclose(x, expected, rtol=1e-12, atol=1e-12)
    assert not np.array_equal(keys, s.keys[:16])


def test_invalid_kernel_output_does_not_destroy_last_valid_state(monkeypatch):
    from lab.final_round_b import state as implementation
    s = state()
    before = s.arrays()

    def invalid(x, m, v, count, keys, *args):
        x = x.copy()
        x[0, 0] = np.nan
        return x, m, v, count+1, keys

    monkeypatch.setattr(implementation, 'advance', invalid)
    with pytest.raises(FloatingPointError, match='nonfinite'):
        s.update(np.arange(16), np.ones((16, 3)), .2, 0., (.9, .99, 1e-8, 1.))
    for name, value in before.items():
        assert np.array_equal(value, s.arrays()[name]), name

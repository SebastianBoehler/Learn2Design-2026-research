"""Policy and cutoff invariants. End-to-end Metal and stock checks run on the Mac separately."""

import numpy as np
import pytest

from lab.valley_next.metal_match.benchmark import Record
from lab.valley_next.metal_match.policy import screen


def test_screen_preserves_fresh_quota_and_stable_order():
    losses = np.r_[np.ones(64), np.zeros(192)]
    np.testing.assert_array_equal(screen(losses, True), [0, 1, 64, 65, 66, 67, 68, 69])
    np.testing.assert_array_equal(screen(losses, False), np.arange(64, 72))
    losses[42] = np.nan
    with pytest.raises(ValueError, match="finite"):
        screen(losses, True)


def test_cutoff_keeps_best_feasible_even_when_late_batch_improves():
    record = Record(20)
    x = np.array([[1.0], [2.0]])
    assert record.admit(20, [9, 2], x, np.array([-1.0, -0.5]), np.array([False, True]), 3)
    assert not record.admit(20.01, [9, 2], x, np.array([-1.0, -0.7]), np.array([True, True]), 3)
    assert record.last == 20 and record.dispatches == 3
    assert record.queries == 2 and record.attempted == 4
    assert record.best == -0.5 and record.improvements == [(20, 2, 2, -0.5)]
    np.testing.assert_array_equal(record.point, x[1])


def test_reopen_only_above_gate_and_keep_eight_transfers():
    from lab.valley_next.metal_match.renewal import needs_pool, transfer_ids

    losses = np.r_[np.zeros(64), np.ones(192)]
    losses[-1] = -1
    np.testing.assert_array_equal(transfer_ids(losses), [255, 64, 65, 66, 67, 68, 69, 70])
    assert not needs_pool(-0.3)
    assert needs_pool(np.nextafter(-0.3, 0.0))
    with pytest.raises(ValueError, match="finite"):
        transfer_ids(losses[:-1])


def test_replacement_pool_matches_recorded_source_and_excludes_target():
    from lab.valley_next.metal_match.bank import rebuild
    from lab.valley_next.metal_match.renewal import source_pool
    from lab.valley.starts import FUSED, orbit
    import json
    from types import SimpleNamespace

    bank = json.loads(rebuild())
    assert len({orbit(e["topology"]) for e in bank["entries"]}) == 48
    library = json.loads((FUSED / "data/assets/lib-v6.json").read_bytes())
    problem = SimpleNamespace(topology_string=library["entries"][0]["topology"])
    with pytest.raises(ValueError, match="distinct usable donor orbits"):
        source_pool(problem, bank["lib_v6"])


def test_adaptive_requires_bank():
    from lab.valley_next.metal_match.benchmark import Search

    with pytest.raises(ValueError, match="requires a donor bank"):
        search = Search.__new__(Search)
        search.run(None, adaptive=True)


def test_progress_uses_recent_decline_and_preserves_best_feasible():
    from lab.valley_next.metal_match.progress import progress_score

    history = np.linspace(0.75, 0.25, 65)
    assert progress_score(0.25, history) == -0.25
    assert progress_score(-0.5, history) == -0.5
    assert progress_score(0.25, history[::-1]) == 0.25
    assert progress_score(np.inf, np.r_[100, history]) == -0.25
    with pytest.raises(ValueError, match="65"):
        progress_score(0.25, history[1:])

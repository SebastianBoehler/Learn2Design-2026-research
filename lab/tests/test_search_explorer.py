"""Evidence boundaries for the local measured search explorer."""
import numpy as np
import pytest

from concept_lab.search_export import checked, digest, progress, projection, screen_points


def event(seconds, losses, flags=None):
    return dict(seconds=seconds, losses=losses,
                feasible=flags if flags is not None else [True] * len(losses))


def test_every_improvement_survives_thinning_and_cutoff():
    rows = [event(1, [3]), event(2, [2]), event(3, [-9], [False]),
            event(4, [None]), event(5, [-.1]), event(10, [-.2]), event(10.1, [-100])]
    curve = progress(rows, 10)
    assert [(p['seconds'], p['best']) for p in curve] == [(1, 3), (2, 2), (5, -.1), (10, -.2)]
    assert curve[-1]['evaluations'] == 6


def test_unreached_and_no_feasible_are_missing_not_zero():
    curve = progress([event(1, [0], [False]), event(2, [None])], 2)
    assert curve[-1]['best'] is None
    assert curve[-1]['current'] is None


def test_bad_clock_and_batch_width_fail():
    with pytest.raises(ValueError, match='clock'):
        progress([event(2, [1]), event(1, [0])], 10)
    with pytest.raises(ValueError):
        progress([event(1, [1, 2], [True])], 10)


def test_screen_vectors_must_match_exact_logged_prefix():
    arrays = dict(candidates=np.ones((2, 3)), losses=np.array([2., 3.]),
                  feasible=np.array([True, False]))
    row = {'trace': [event(1, [2, 3], [True, False]), event(2, [0])]}
    points = screen_points(row, arrays)
    assert [p['seconds'] for p in points] == [1, 1]
    arrays['losses'][0] = 1
    with pytest.raises(ValueError, match='prefix'):
        screen_points(row, arrays)


def test_hash_mismatch_and_outside_root_are_rejected(tmp_path):
    p = tmp_path / 'raw.json'
    p.write_text('{}')
    assert checked(tmp_path, 'raw.json', digest(p)) == p
    with pytest.raises(ValueError, match='identity'):
        checked(tmp_path, 'raw.json', '0' * 64)
    with pytest.raises(ValueError, match='identity'):
        checked(tmp_path, '../outside', '0' * 64)


def test_projection_reconstructs_rank_two_vectors_and_fixes_signs():
    vectors = np.array([[0, 0, 0], [1, 0, 0], [0, 2, 0], [1, 2, 0]], float)
    center, basis, variance = projection(vectors)
    assert np.allclose(((vectors-center) @ basis.T) @ basis + center, vectors)
    assert sum(variance) == pytest.approx(1)
    assert all(axis[np.argmax(abs(axis))] > 0 for axis in basis)

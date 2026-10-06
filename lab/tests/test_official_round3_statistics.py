"""Protect paired cases, repeated-seed weighting and checkpoint uncertainty."""
from pathlib import Path

import pytest

from lab.analysis.official_round3_review import analyze
from lab.analysis.official_round3_statistics import (
    checkpoint_gain_bound, paired_summary, topology_average,
)


def test_pairing_refuses_missing_cases():
    with pytest.raises(ValueError, match='same complete case'):
        paired_summary({'a': 0, 'b': 1}, {'a': 0, 'c': 1})


def test_influential_case_can_reverse_mean():
    result = paired_summary({'a': -10, 'b': 1, 'c': 1}, {'a': 0, 'b': 0, 'c': 0})
    assert result['mean_a_minus_b'] < 0
    assert result['leave_one_case_out']['a'] == 1
    assert result['a_wins'] == 1
    assert result['most_influential_case'] == 'a'


def test_repeats_do_not_add_topology_weight():
    rows = [dict(topology='a', optimizer_seed=i, loss=0) for i in range(4)]
    rows.append(dict(topology='b', optimizer_seed=0, loss=10))
    averages = topology_average(rows)
    assert sum(averages.values()) / len(averages) == 5
    with pytest.raises(ValueError, match='Duplicate'):
        topology_average(rows + [rows[0]])


def test_conservative_checkpoint_gain_is_not_exact():
    result = checkpoint_gain_bound(0.3, 0.1, False)
    assert result['gain'] == pytest.approx(0.2)
    assert result['interpretation'] == 'upper_bound_on_gain'
    assert checkpoint_gain_bound(0.3, 0.1, True)['interpretation'] == 'exact_gain'
    assert checkpoint_gain_bound(None, 0.1, False)['gain'] is None
    with pytest.raises(ValueError, match='cannot beat final'):
        checkpoint_gain_bound(0.05, 0.1, False)


def test_released_round3_grid_and_paired_evidence():
    release = Path(__file__).resolve().parents[2] / 'run_data/official_round3/1dc4d6e7d0ff/round3'
    result = analyze(release)
    assert (result['participants'], result['runs'], result['checkpoints']) == (67, 670, 4020)
    assert result['verified_manifest_files'] == 408
    assert result['exact_checkpoint_counts'][240] == 670
    assert result['exact_checkpoint_counts'][180] == 138
    winner = next(r for r in result['own_vs_all_paired'] if r['rank'] == 1)
    assert winner['a_wins'] == 0
    assert winner['loo_min'] > 0.69
    assert result['own_last_hour_gain']['interpretation'] == 'upper_bound_on_gain'


def test_monthly_context_preserves_distinct_cases():
    from lab.analysis.official_round_history import monthly_context
    root = Path(__file__).resolve().parents[2]
    result = monthly_context([
        root / 'run_data/official_round2/53c672eca12d/competition_data/round1',
        root / 'run_data/official_round2/53c672eca12d/competition_data/round2',
        root / 'run_data/official_round3/1dc4d6e7d0ff/round3',
    ])
    assert [r['participant_count'] for r in result['rounds']] == [43, 60, 67]
    assert all(r['shared_topology_count'] == 0 for r in result['topology_overlap'])
    assert result['supports_paired_cross_round_method_effect'] is False

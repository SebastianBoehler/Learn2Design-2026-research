"""Observation-only capture, matched memories, sparse pairs and exact identities."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.overnight_wave import telemetry
from lab.second_wave.portfolio_audit import Audit as OriginalAudit


def setup(tmp_path):
    row = {}
    algorithm = SimpleNamespace(inner=SimpleNamespace(_portfolio=OriginalAudit(tmp_path, row)))
    return telemetry.install(algorithm, tmp_path, row), row, algorithm


def wave(audit, step, value=1., complete=16, seconds=None):
    obj = SimpleNamespace(time_elapsed=step if seconds is None else seconds,
                          time_steps=[step if seconds is None else seconds])
    x = np.arange(48, dtype=float).reshape(16, 3) + step
    m, v = x/10, x*x/100
    age, best = np.full(16, step-1), np.full(16, np.inf)
    loss = np.arange(16, dtype=float) + value
    audit.evaluation_counts = (1000+(step-1)*16, 1000+(step-1)*16+complete)
    audit.evaluated(step, obj, x, m, v, age, x.copy(), best,
                    loss, 2*x, np.ones(16, bool), np.zeros(16))
    return x, m, v, age, obj


def test_sparse_pairs_terminal_and_best_match_evaluated_memory(tmp_path):
    audit, row, _ = setup(tmp_path)
    for step in range(1, 54):
        x, m, v, age, _ = wave(audit, step, value=1/step)
    # Optimizer mutation after evaluation must not corrupt retained evidence.
    x[:] = m[:] = v[:] = -100
    age[:] = 0
    audit.finish()
    result = telemetry.verify(row, tmp_path)
    assert result['last_step'] == 53
    assert result['sparse_states'] == 4
    with np.load(tmp_path/row['telemetry']['last_evaluated']['file']) as state:
        np.testing.assert_array_equal(state['x'], np.arange(48).reshape(16, 3)+53)
        np.testing.assert_array_equal(state['m'], state['x']/10)
        np.testing.assert_array_equal(state['age'], 52)
        assert int(state['eval_count_after']) == 1848
    assert row['telemetry']['simulator_evaluations_added'] == 0
    assert len(list(tmp_path.glob('*.npz'))) == 6


def test_decision_states_preserve_lineage_and_new_archive_identity(tmp_path):
    audit, row, _ = setup(tmp_path)
    x, m, v, age, obj = wave(audit, 1)
    audit.state('selection-before', 1, obj, x, m, v, age, x, np.ones(16))
    audit.selection(1, [1], [0])
    audit.state('selection-after', 1, obj, x, m, v, age, x, np.ones(16))
    wave(audit, 2, value=.5)
    assert audit.ids[1] == 16 and audit.best_ids[1] == 16
    audit.finish()
    telemetry.verify(row, tmp_path)
    row['portfolio_audit']['events'][0]['lineage'] = 99
    with pytest.raises(ValueError, match='lineage'):
        telemetry.verify(row, tmp_path)


def test_partial_or_overdeadline_wave_cannot_replace_best(tmp_path):
    audit, row, _ = setup(tmp_path)
    wave(audit, 1, value=2.)
    wave(audit, 2, value=.1, seconds=14401.)
    wave(audit, 3, value=.01, complete=4, seconds=14402.)
    wave(audit, 4, value=.001, complete=0, seconds=14403.)
    audit.finish()
    result = telemetry.verify(row, tmp_path)
    assert not result['complete_last_wave'] and result['last_step'] == 3
    assert row['telemetry']['empty_returns'] == 1
    assert row['telemetry']['improvements'][-1]['loss'] == 2.
    assert row['telemetry']['evaluated_waves'] == 3


def test_exact_byte_tampering_detected_and_install_is_single_use(tmp_path):
    audit, row, algorithm = setup(tmp_path)
    with pytest.raises(ValueError, match='once before'):
        telemetry.install(algorithm, tmp_path, row)
    wave(audit, 1)
    audit.finish()
    audit.finish()  # Cleanup is safe after successful explicit flush.
    with pytest.raises(ValueError, match='finished'):
        wave(audit, 2)
    path = tmp_path/row['telemetry']['last_evaluated']['file']
    with path.open('ab') as stream:
        stream.write(b'changed')
    with pytest.raises(ValueError, match='identity'):
        telemetry.verify(row, tmp_path)


def test_missing_pair_rejected_even_when_remaining_hashes_are_valid(tmp_path):
    audit, row, _ = setup(tmp_path)
    for step in range(1, 52):
        wave(audit, step)
    audit.finish()
    row['portfolio_audit']['states'].pop()
    with pytest.raises(ValueError, match='cadence'):
        telemetry.verify(row, tmp_path)


def test_failed_before_any_evaluation_flushes_without_fabricating_state(tmp_path):
    audit, row, _ = setup(tmp_path)
    audit.finish()
    assert row['telemetry']['finished'] and not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match='incomplete'):
        telemetry.verify(row, tmp_path)

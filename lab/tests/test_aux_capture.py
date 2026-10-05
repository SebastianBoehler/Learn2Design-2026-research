"""Regular diagnostics must observe both halves of a two-chunk population."""
from types import SimpleNamespace

import numpy as np
import pytest

from lab.followup_wave.aux_capture import Capture, verify
from lab.fresh_panel_fu.aux_capture import Capture as FUCapture


def frames(tmp_path, calls=401, improve_at=None):
    row = {}
    capture = Capture(tmp_path, row)
    obj = SimpleNamespace(power_thresholds=dict(hard=10., soft=10., detector=10.),
                          eval_count=0, time_elapsed=0.)
    for call in range(1, calls + 1):
        x = np.full((8, 2), call % 2, dtype=float)
        loss = np.ones(8)
        if call == improve_at:
            loss[0] = .5
        aux = dict(is_feasible=np.ones(8, dtype=bool), penalty=np.zeros(8),
                   sensitivity_loss=loss, power_values={
                       name: np.ones((8, 1)) for name in obj.power_thresholds})
        obj.eval_count += 8
        obj.time_elapsed = call
        capture.observe(obj, x, loss, np.zeros_like(x), aux)
    capture.record['gradient_wrapper_ns'] = 1
    return row, obj


def test_regular_cadence_covers_both_chunks_without_extra_evaluations(tmp_path):
    row, obj = frames(tmp_path)
    records = row['aux_capture']['records']
    assert [r['call'] for r in records] == [1, 100, 201, 300, 401]
    assert [r['call'] % 2 for r in records if r['periodic']] == [0, 1, 0, 1]
    assert obj.eval_count == 401 * 8
    assert row['aux_capture']['simulator_evaluations_added'] == 0
    assert row['aux_capture']['time_semantics'] == 'post_call_observation'
    assert verify(row, tmp_path)['valid']
    assert FUCapture is Capture


def test_improvements_remain_separate_from_periodic_sampling(tmp_path):
    row, _ = frames(tmp_path, calls=100, improve_at=42)
    records = row['aux_capture']['records']
    assert [r['call'] for r in records] == [1, 42, 100]
    assert records[1]['improved'] is True
    assert records[1]['periodic'] is False
    assert records[2]['improved'] is False
    assert verify(row, tmp_path)['valid']


def test_legacy_capture_is_verified_without_relabeling_it(tmp_path):
    row, _ = frames(tmp_path, calls=100)
    capture = row['aux_capture']
    capture['version'] = 2
    capture.pop('cadence_scheme')
    capture.pop('time_semantics')
    for item in capture['records']:
        item.pop('periodic')
        item.pop('first')
    assert verify(row, tmp_path)['valid']
    assert capture['version'] == 2


def test_wrong_capture_reason_or_clock_semantics_is_rejected(tmp_path):
    row, _ = frames(tmp_path, calls=100)
    row['aux_capture']['records'][-1]['periodic'] = False
    with pytest.raises(ValueError, match='selection'):
        verify(row, tmp_path)
    row['aux_capture']['records'][-1]['periodic'] = True
    row['aux_capture']['time_semantics'] = 'official_admission'
    with pytest.raises(ValueError, match='semantics'):
        verify(row, tmp_path)

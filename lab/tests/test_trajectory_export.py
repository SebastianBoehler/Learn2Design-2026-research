"""Replay edges retain exact evaluated archive ancestry rather than current slots."""
import json

from concept_lab.trajectory_export import build
from lab.tests.test_trajectory import fixture, evaluate


def test_export_uses_fixed_basis_and_archive_parent(tmp_path):
    obj, recorder, path = fixture(tmp_path)
    evaluate(obj, recorder, [1., 2.])
    evaluate(obj, recorder, [3., 4.])
    recorder.replace(obj, 1, 'selection', parent_slot=0)
    evaluate(obj, recorder, [4., 5.])
    recorder.close(obj, 'complete')
    export = build(path, tmp_path)
    branch = [e for e in export['edges'] if e[2] == 'branch']
    assert branch == [[0, 5, 'branch']]
    assert export['points'][0]['evaluation'] == 1
    assert export['points'][5]['candidate'] == 'candidate-2'
    assert [e for e in export['edges'] if e[2] == 'path'] == [[0, 2, 'path'], [1, 3, 'path'], [2, 4, 'path']]
    json.dumps(export, allow_nan=False)


def test_live_prefix_has_no_invented_terminal(tmp_path):
    obj, recorder, path = fixture(tmp_path)
    evaluate(obj, recorder, [1., 2.])
    try:
        assert build(path, tmp_path)['terminal'] is None
    finally:
        recorder.close(obj, 'complete')

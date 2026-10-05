"""A serialization error retains its exact field path and fails the arm."""
import json
import math

import pytest

from lab.fresh_panel.result_persistence import save_result


def test_nonfinite_result_writes_failure_receipt_and_raises(tmp_path):
    row = dict(source='frozen-source', assignment={'index': 3},
               allocation={'job_id': 'example'}, ended_at='now', files={'curve.json': 'hash'},
               power_redistribution={'stages': [{'predicted_gain': math.nan}]})
    with pytest.raises(ValueError, match='Out of range float'):
        save_result(tmp_path, row)
    assert not (tmp_path / 'result.json').exists()
    receipt = json.loads((tmp_path / 'serialization-failure.json').read_text())
    assert receipt['status'] == 'serialization_failed'
    assert receipt['nonfinite_paths'] == [
        '$.power_redistribution.stages[0].predicted_gain']
    assert receipt['files'] == {'curve.json': 'hash'}

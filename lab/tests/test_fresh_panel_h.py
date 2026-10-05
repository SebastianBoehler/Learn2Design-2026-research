"""H-only continuation uses exact retained controls and full budget."""
from pathlib import Path
import pytest

from lab.fresh_panel_h.plan import prepare
from lab.fresh_panel_h.preparation import authorized, controls_check
from lab.fresh_panel_h.protocol import EXPERIMENT, INDICES, assignment


def test_four_registered_h_arms_bind_complete_controls():
    authorized()
    controls = controls_check()
    assert list(INDICES) == [1, 3, 5, 7]
    assert set(controls['controls']) == {'0', '2', '4', '6'}
    assert all(assignment(i)['method'] == 'H' for i in INDICES)
    with pytest.raises(ValueError, match='unregistered'):
        assignment(0)


def test_science_plan_is_four_hours_with_no_requeue(tmp_path):
    name = 'fresh-panel-h-test-arm-1'
    spec = prepare(tmp_path / 'arm', Path('/mnt/lustre/work/gehler/gfh527/learn2design/test'),
                   name, 'a' * 64, '/usr/bin/python3', 1)
    assert (spec.experiment, spec.gpus, spec.time_limit) == (EXPERIMENT, 1, '04:35:00')
    batch = (tmp_path / 'arm/job.sbatch').read_text()
    assert '#SBATCH --no-requeue' in batch
    assert 'lab.fresh_panel.coordinator' in batch

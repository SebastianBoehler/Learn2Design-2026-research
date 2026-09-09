import hashlib
from pathlib import Path

import pytest

from lab.donor_structure.mlcloud_plan import prepare_plan


def test_exact_one_gpu_time_cap_and_late_start_rejection(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp103-test')
    spec = prepare_plan(tmp_path, remote, 'exp103-test-science', 'a'*64)
    batch = (tmp_path/'job.sbatch').read_bytes()
    assert spec.time_limit == '02:25:00'
    assert spec.gpus == 1 and spec.cpus == 4 and spec.memory == '32G'
    assert spec.experiment == 'EXP-103-donor-joint-structure'
    assert spec.script_sha256 == hashlib.sha256(batch).hexdigest()
    assert b'datetime(2026,9,8,19,30,tzinfo=timezone.utc)' in batch
    assert b'lab.donor_structure.runner' in batch
    assert b'--source ' + b'a'*64 in batch
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path, remote, 'exp103-test-science', 'a'*64)


@pytest.mark.parametrize('remote', ['/tmp/exp103-test',
    '/mnt/lustre/work/gehler/gfh527/learn2design/exp100-test',
    '/mnt/lustre/work/gehler/gfh527/learn2design/exp103-test/../exp103-other'])
def test_wrong_cleanup_scope_rejected(tmp_path, remote):
    with pytest.raises(ValueError):
        prepare_plan(tmp_path, Path(remote), 'exp103-test-science', 'a'*64)

import hashlib
from pathlib import Path
import pytest
from lab.parallel_plan import prepare_plan


def test_fixed_single_gpu_budget_and_exact_script_binding(tmp_path):
    root=Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp087-test')
    spec=prepare_plan(tmp_path,root,'exp087-test','a'*64)
    assert spec.gpus==1 and spec.time_limit=='1-02:00:00'
    assert spec.controller_timeout_seconds>26*3600
    batch=(tmp_path/'job.sbatch').read_bytes()
    assert hashlib.sha256(batch).hexdigest()==spec.script_sha256
    assert b'control/submission.py' in batch and b'lab.parallel_bootstrap' in batch
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path,root,'exp087-test','a'*64)


def test_other_campaign_root_is_rejected(tmp_path):
    with pytest.raises(ValueError,match='deployment root'):
        prepare_plan(tmp_path,Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp086-test'),
                     'exp087-test','a'*64)

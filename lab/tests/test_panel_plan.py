"""Confirmation reserves exactly two persistent lanes with an absolute deadline."""
import hashlib
from pathlib import Path
import pytest


def test_persistent_lane_has_frozen_resources_deadline_and_cache_policy(tmp_path):
    from lab.reset_age.panel_plan import prepare_plan
    root = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp108-test')
    for lane in ('a','b'):
        spec = prepare_plan(tmp_path/lane,root,'exp108-test-'+lane,'a'*64,lane)
        batch = (tmp_path/lane/'job.sbatch').read_bytes()
        assert spec.time_limit == '22:00:00' and spec.gpus == 1
        assert spec.cpus == 4 and spec.memory == '32G'
        assert spec.campaign_dir == root/lane/'science'
        assert spec.script_sha256 == hashlib.sha256(batch).hexdigest()
        for value in ['lab.reset_age.panel_runner','--lane '+lane,'--root '+str(root),
            '2026-09-11T07:00:00+02:00','timeout --kill-after=10s',
            'JAX_ENABLE_COMPILATION_CACHE=false','PYTHONDONTWRITEBYTECODE=1']:
            assert value in batch.decode()
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path/'a',root,'exp108-test-a','a'*64,'a')


def test_invalid_lane_or_unscoped_root_is_rejected(tmp_path):
    from lab.reset_age.panel_plan import prepare_plan
    for root,lane in [(Path('/tmp/exp108-test'),'a'),
        (Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp108-test'),'c')]:
        with pytest.raises(ValueError): prepare_plan(tmp_path,root,'exp108-test','a'*64,lane)

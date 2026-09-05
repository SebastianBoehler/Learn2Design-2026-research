"""Bounded single-GPU packages cannot target an existing campaign family."""
import hashlib
from pathlib import Path
import subprocess
import pytest
from lab.experiments.exp084.mlcloud_plan import prepare_plan

ROOT = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp084-test')


@pytest.mark.parametrize('stage,time_limit', [('probe', '00:30:00'), ('science', '14:00:00')])
def test_plan_resources_script_hash_and_freshness(tmp_path, stage, time_limit):
    kwargs = dict(stage=stage, task_id='exp084-test-' + stage,
                  submission_nonce='exp084-test-' + stage, remote_root=ROOT, source='a' * 64)
    spec = prepare_plan(tmp_path, **kwargs)
    assert (spec.gpus, spec.cpus, spec.memory, spec.time_limit) == (1, 4, '32G', time_limit)
    assert (spec.cluster, spec.user, spec.account) == ('galvani', 'gfh527', 'gehler')
    script = (tmp_path / 'job.sbatch').read_bytes()
    assert hashlib.sha256(script).hexdigest() == spec.script_sha256
    assert b'lab.experiments.exp084.' in script
    assert b'JAX_ENABLE_X64=1' in script
    subprocess.run(['bash', '-n', str(tmp_path / 'job.sbatch')], check=True)
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path, **kwargs)


def test_other_campaign_root_rejected(tmp_path):
    with pytest.raises(ValueError, match='dedicated'):
        prepare_plan(tmp_path, stage='science', task_id='exp084-test',
                     submission_nonce='exp084-test', remote_root=ROOT.with_name('exp082-live'), source='a' * 64)

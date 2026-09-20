"""Deployment ownership is durable before any externally visible launch."""
import hashlib
from pathlib import Path
import pytest
from lab.reset_age.mlcloud_plan import prepare_plan


def test_pointer_cannot_be_reused_or_adopted(tmp_path):
    from lab.reset_age.transport import publish
    p=tmp_path/'latest.json'
    row=dict(name='one',source='a'*64,local_root='/one',remote_root='/remote/one')
    publish(p,row,initial=True)
    with pytest.raises(FileExistsError):publish(p,row,initial=True)
    with pytest.raises(ValueError):publish(p,{**row,'name':'two'})
    publish(p,{**row,'science_job_id':'123'})


def test_dependency_remains_hashed_and_exact(tmp_path):
    from lab.reset_age.transport import dependent_plan
    spec=prepare_plan(tmp_path,Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp106-test'),
                      'exp106-test-science','a'*64,383,'diagnostic')
    prior=dict(kind='afterok',job_id='123',cluster='galvani',user='gfh527',account='gehler',job_name='smoke')
    updated=dependent_plan(tmp_path,spec,prior)
    batch=(tmp_path/'job.sbatch').read_bytes()
    assert b'#SBATCH --dependency=afterok:123\n' in batch
    assert updated.script_sha256==hashlib.sha256(batch).hexdigest()
    with pytest.raises(ValueError):dependent_plan(tmp_path,updated,{**prior,'user':'someone'})

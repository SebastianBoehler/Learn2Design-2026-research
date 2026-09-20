"""A sealed confirmation uses two own-smoke-dependent lanes and durable exact IDs."""
import json
from pathlib import Path
import pytest


def test_unsealed_deploy_never_connects(tmp_path,monkeypatch):
    from lab.reset_age import panel_deploy,panel_seal
    monkeypatch.setattr(panel_seal,'SEAL',tmp_path/'absent.json')
    def forbidden(*args): raise AssertionError('unsealed connection')
    monkeypatch.setattr(panel_deploy,'ssh',forbidden)
    with pytest.raises(FileNotFoundError): panel_deploy.deploy()


def test_existing_pointer_denies_resubmission_before_connecting(tmp_path,monkeypatch):
    from lab.reset_age import panel_deploy
    monkeypatch.setattr(panel_deploy,'require_seal',lambda:{})
    monkeypatch.setattr(panel_deploy,'ROOT',tmp_path)
    pointer = tmp_path/'run_data/exp108/latest.json'
    pointer.parent.mkdir(parents=True)
    pointer.write_text('{}')
    with pytest.raises(FileExistsError): panel_deploy.deploy()


def test_both_exact_ids_are_durable_before_publishing_job_registry(tmp_path,monkeypatch):
    from lab.reset_age import panel_deploy
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp108-test')
    row = dict(name='exp108-test',source='a'*64,local_root=str(tmp_path),remote_root=str(remote),lanes={})
    pointer = tmp_path/'latest.json';pointer.write_text(json.dumps(row))
    seen = []
    def dispatch(local,root,spec):
        seen.append((local,spec))
        if local.name == 'science':
            batch = (local/'control/job.sbatch').read_text()
            assert f'#SBATCH --dependency=afterok:{100+len(seen)-1}' in batch
        return dict(job_id=str(100+len(seen)),cluster=spec.cluster,user=spec.user,
                    account=spec.account,job_name=spec.job_name)
    monkeypatch.setattr(panel_deploy,'dispatch',dispatch)
    def publish(command):
        persisted = json.loads(pointer.read_text())
        assert persisted['lanes']['a']['science_job_id']=='102'
        assert persisted['lanes']['b']['science_job_id']=='104'
        assert 'write_json_durable_no_clobber' in command
        return b''
    monkeypatch.setattr(panel_deploy,'ssh',publish)
    panel_deploy.launch_lanes(tmp_path,remote,row,pointer)
    assert [str(p.relative_to(tmp_path)) for p,_ in seen] == ['a/smoke','a/science','b/smoke','b/science']
    assert json.loads((tmp_path/'jobs.json').read_text()) == {'source':'a'*64,'jobs':{'a':'102','b':'104'}}

"""Only lane A may install, and lane B requires the same immutable runtime receipt."""
import json
import subprocess
import pytest


def setup(tmp_path,monkeypatch):
    from lab.reset_age import panel_setup
    (tmp_path/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'101','b':'102'})))
    monkeypatch.setenv('SLURM_JOB_ID','101')
    calls = []
    def run(command,**kwargs):
        calls.append(command)
        if 'venv' in command:
            (tmp_path/'venv/bin').mkdir(parents=True)
            (tmp_path/'venv/bin/python').write_text('test-runtime-boundary')
    monkeypatch.setattr(panel_setup.subprocess,'run',run)
    return panel_setup,calls


def test_one_installer_and_exact_shared_receipt(tmp_path,monkeypatch):
    module,calls = setup(tmp_path,monkeypatch)
    python = module.prepare_runtime(tmp_path,'a','a'*64)
    assert len(calls)==2 and calls[1][2:4] == ['pip','install']
    monkeypatch.setenv('SLURM_JOB_ID','102')
    assert module.prepare_runtime(tmp_path,'b','a'*64) == python
    assert len(calls)==2
    monkeypatch.setenv('SLURM_JOB_ID','101')
    with pytest.raises(FileExistsError): module.prepare_runtime(tmp_path,'a','a'*64)


def test_install_failure_never_publishes_ready_or_allows_retry(tmp_path,monkeypatch):
    module,_ = setup(tmp_path,monkeypatch)
    def fail(*args,**kwargs): raise subprocess.CalledProcessError(1,args[0])
    monkeypatch.setattr(module.subprocess,'run',fail)
    with pytest.raises(subprocess.CalledProcessError): module.prepare_runtime(tmp_path,'a','a'*64)
    assert not (tmp_path/'runtime-ready.json').exists()
    with pytest.raises(FileExistsError): module.prepare_runtime(tmp_path,'a','a'*64)


def test_wrong_job_or_stale_receipt_cannot_enter_runtime(tmp_path,monkeypatch):
    module,calls = setup(tmp_path,monkeypatch)
    monkeypatch.setenv('SLURM_JOB_ID','other-job')
    with pytest.raises(ValueError): module.prepare_runtime(tmp_path,'a','a'*64)
    assert not calls
    monkeypatch.setenv('SLURM_JOB_ID','102')
    (tmp_path/'runtime-ready.json').write_text('{"source":"stale"}')
    with pytest.raises(ValueError): module.prepare_runtime(tmp_path,'b','a'*64)

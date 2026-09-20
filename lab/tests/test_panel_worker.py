"""The scientific worker checks the seal and exact context before runtime probing."""
import json
import pytest


def test_unsealed_worker_never_collects_runtime_or_constructs_target(tmp_path,monkeypatch):
    from lab.public_reference import worker
    from lab.reset_age import panel_seal
    monkeypatch.setattr(panel_seal,'SEAL',tmp_path/'absent.json')
    def forbidden(): raise AssertionError('runtime collection before seal')
    monkeypatch.setattr(worker,'collect_runtime_provenance',forbidden)
    with pytest.raises(FileNotFoundError):
        worker.run(tmp_path/'runtime_probe.json','a'*64,1000001,age_stage='confirmation')


def test_worker_binds_output_job_cache_policy_and_returns_charged_callback(tmp_path,monkeypatch):
    from lab.reset_age.panel_context import create_context
    from lab.reset_age import panel_worker, panel_seal
    from lab.tests.test_panel_seal import seal_fixture
    path = tmp_path/'seal.json';path.write_text(json.dumps(seal_fixture()))
    monkeypatch.setattr(panel_seal,'SEAL',path)
    (tmp_path/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'101','b':'102'})))
    context = create_context(tmp_path,'a'*64,'a',0)
    monkeypatch.chdir(context.parent)
    monkeypatch.setenv('SLURM_JOB_ID','101')
    for key,value in [('JAX_ENABLE_X64','1'),('PYTHONHASHSEED','0'),
        ('JAX_ENABLE_COMPILATION_CACHE','false'),('PYTHONDONTWRITEBYTECODE','1')]:
        monkeypatch.setenv(key,value)
    bases,callback = panel_worker.prepare_worker('a'*64,1000001,None,context.parent/'runtime_probe.json')
    assert len(bases)==5 and callable(callback)
    with pytest.raises(ValueError):
        panel_worker.prepare_worker('a'*64,1000001,None,tmp_path/'wrong.json')
    monkeypatch.setenv('JAX_ENABLE_COMPILATION_CACHE','true')
    with pytest.raises(ValueError):
        panel_worker.prepare_worker('a'*64,1000001,None,context.parent/'runtime_probe.json')


def test_confirmation_cache_policy_is_retained_in_runtime_fingerprint(monkeypatch):
    from lab.reset_age.panel_worker import retain_cache_policy
    from lab.campaigns.runtime_provenance import validate_runtime_provenance
    from lab.tests.panel_fixtures import runtime, resign
    row = runtime()
    for key in ('JAX_ENABLE_COMPILATION_CACHE','PYTHONDONTWRITEBYTECODE'):
        del row['environment'][key]
    resign(row)
    before = row['runtime_fingerprint']
    monkeypatch.setenv('JAX_ENABLE_COMPILATION_CACHE','false')
    monkeypatch.setenv('PYTHONDONTWRITEBYTECODE','1')
    retained = retain_cache_policy(row)
    assert retained['environment']['JAX_ENABLE_COMPILATION_CACHE'] == 'false'
    assert retained['environment']['PYTHONDONTWRITEBYTECODE'] == '1'
    assert retained['runtime_fingerprint'] != before
    validate_runtime_provenance(retained)
